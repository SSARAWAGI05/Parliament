"""
Debate Orchestrator (Deliberative + Sticky Round Robin Version)

Architecture:

Agent turn:
→ Router assigns endpoint
→ Plan generated on that endpoint
→ Speech generated on that endpoint
→ Moderator evaluates
→ Memory updated
→ Re-plan + regenerate ONCE on SAME endpoint
→ Next agent → next endpoint
"""

import time

from config.settings import (
    DEFAULT_AGENT_COUNT,
    DEFAULT_ROUNDS,
    TURN_DELAY_SECONDS,
    ENABLE_MODERATOR,
    ENABLE_JUDGE,
    MAX_REPAIR_ATTEMPTS
)

from debate.agents import (
    DebateAgent,
    AFFIRMATIVE_PERSONAS,
    NEGATIVE_PERSONAS
)

from debate.history import DebateHistory
from moderation.moderator import moderate
from memory.hallucination_memory import HallucinationMemory
from memory.verified_facts import VerifiedFacts
from repair.claim_repair import format_moderation_results

# ⭐ NEW — router
from core.router import router
from judge.judge import judge_debate


###############################################################
# CREATE AGENTS
###############################################################

def create_agents(agent_count):

    if agent_count % 2 != 0:
        raise ValueError("Agent count must be even.")

    agents = []
    half = agent_count // 2

    for i in range(half):

        agents.append(
            DebateAgent(
                i + 1,
                "AFFIRMATIVE",
                AFFIRMATIVE_PERSONAS[i % len(AFFIRMATIVE_PERSONAS)]
            )
        )

        agents.append(
            DebateAgent(
                i + 1,
                "NEGATIVE",
                NEGATIVE_PERSONAS[i % len(NEGATIVE_PERSONAS)]
            )
        )

    return agents


###############################################################
# EPISTEMIC TRACKER (FOR JUDGE)
###############################################################

class EpistemicTracker:
    """
    Accumulates per-side moderator verdict counts
    across the entire debate for the Judge to use.
    """

    def __init__(self):
        self.data = {
            "aff_supported": 0,
            "aff_contradicted": 0,
            "aff_overstated": 0,
            "aff_mixed": 0,
            "aff_unverifiable": 0,
            "neg_supported": 0,
            "neg_contradicted": 0,
            "neg_overstated": 0,
            "neg_mixed": 0,
            "neg_unverifiable": 0,
        }

    def record(self, side, verdict):
        prefix = "aff" if side == "AFFIRMATIVE" else "neg"
        key = f"{prefix}_{verdict.lower()}"
        if key in self.data:
            self.data[key] += 1

    def get_data(self):
        return dict(self.data)


###############################################################
# PROCESS MODERATION RESULTS
###############################################################

def process_moderation(results, hallucination_memory, verified_facts,
                       epistemic_tracker=None, side=None):

    if not results:
        return False

    repair_needed = False

    supported = 0
    contradicted = 0
    overstated = 0
    mixed = 0
    unverifiable = 0

    for r in results:

        claim = r.get("claim")
        verdict = r.get("verdict")
        confidence = r.get("confidence", 0)

        if verdict == "CONTRADICTED":
            hallucination_memory.add(claim)
            contradicted += 1
            repair_needed = True

        elif verdict == "OVERSTATED":
            hallucination_memory.add(claim)
            overstated += 1
            repair_needed = True

        elif verdict == "SUPPORTED" and confidence >= 0.55:
            verified_facts.add(claim)
            supported += 1

        elif verdict == "MIXED":
            mixed += 1

        else:
            unverifiable += 1

        # Track for judge
        if epistemic_tracker and side:
            epistemic_tracker.record(side, verdict)

    print("\nModerator Summary:")
    print(f"SUPPORTED: {supported}")
    print(f"CONTRADICTED: {contradicted}")
    print(f"OVERSTATED: {overstated}")
    print(f"MIXED: {mixed}")
    print(f"UNVERIFIABLE: {unverifiable}\n")

    return repair_needed


def build_repair_brief(results, verified_facts):
    """
    Convert moderator results into actionable repair instructions.
    """

    brief = {
        "contradicted": [],
        "mixed_or_unverifiable": [],
        "verified_facts": verified_facts.get_all(),
        "actions": [],
        "moderation_evidence": format_moderation_results(results or [])
    }

    for result in results or []:
        verdict = result.get("verdict")
        claim = result.get("claim", "")

        if verdict == "CONTRADICTED":
            brief["contradicted"].append({
                "claim": claim,
                "action": "REMOVE",
            })
            brief["actions"].append(f"REMOVE: {claim}")
        elif verdict == "OVERSTATED":
            brief["mixed_or_unverifiable"].append({
                "claim": claim,
                "action": "REPLACE_WITH_VERIFIED" if brief["verified_facts"] else "HEDGE",
            })
            action = "REPLACE_WITH_VERIFIED" if brief["verified_facts"] else "HEDGE"
            brief["actions"].append(f"{action}: {claim}")
        elif verdict in {"MIXED", "UNVERIFIABLE"}:
            brief["mixed_or_unverifiable"].append({
                "claim": claim,
                "action": "HEDGE",
            })
            brief["actions"].append(f"HEDGE: {claim}")

    if brief["verified_facts"]:
        for fact in brief["verified_facts"]:
            brief["actions"].append(f"REPLACE_WITH_VERIFIED: {fact}")

    return brief


def summarize_repair_brief(repair_brief):
    if not repair_brief:
        return {}

    return {
        "contradicted_count": len(repair_brief.get("contradicted", [])),
        "hedge_count": len(repair_brief.get("mixed_or_unverifiable", [])),
        "verified_reuse_count": len(repair_brief.get("verified_facts", [])),
        "actions": list(repair_brief.get("actions", []))[:8],
    }


###############################################################
# RUN DEBATE
###############################################################

def run_debate(topic, agents_count=DEFAULT_AGENT_COUNT, rounds=DEFAULT_ROUNDS, enable_moderator=None):

    if enable_moderator is None:
        enable_moderator = ENABLE_MODERATOR

    print("\n🎭 Debate Begins\n")

    agents = create_agents(agents_count)
    history = DebateHistory()
    hallucination_memory = HallucinationMemory()
    verified_facts = VerifiedFacts()
    epistemic_tracker = EpistemicTracker()

    turn_counter = 1

    for r in range(rounds):

        print(f"\n====== ROUND {r+1} ======\n")
        last_speaker = "None"

        for agent in agents:

            ###################################################
            # ⭐ ROUTER ASSIGNS ENDPOINT (STICKY FOR TURN)
            ###################################################

            endpoint = router.next_endpoint()
            agent.current_endpoint = endpoint

            print(f"{agent.name} using endpoint → {endpoint}")

            ###################################################
            # EVIDENCE
            ###################################################

            evidence = agent.gather_evidence(topic)
            context = history.get_context(verified_facts=verified_facts.get_all())

            ###################################################
            # PLAN
            ###################################################

            plan = agent.plan(
                topic,
                context,
                evidence,
                verified_facts.get_all(),
                endpoint
            )

            ###################################################
            # FIRST SPEECH
            ###################################################

            speech = agent.speak(
                topic,
                context,
                evidence,
                plan,
                hallucination_memory.get_all(),
                verified_facts.get_all(),
                last_speaker,
                endpoint
            )

            ###################################################
            # MODERATION & REGENERATION LOOP
            ###################################################

            regenerate = False
            moderation_results = []
            max_retries = MAX_REPAIR_ATTEMPTS
            retries = 0
            repair_brief = None

            while True:
                if enable_moderator:
                    print("🔎 Moderator evaluating claims...")
                    try:
                        moderation_results = moderate(speech, evidence_context=evidence)
                        regenerate = process_moderation(
                            moderation_results,
                            hallucination_memory,
                            verified_facts,
                            epistemic_tracker,
                            agent.side
                        )
                    except Exception as e:
                        print("⚠ Moderator error:", e)
                        regenerate = False

                if not regenerate or retries >= max_retries:
                    if regenerate:
                        print(f"⚠ Agent {agent.name} failed to correct hallucinations after {max_retries} retries. Logging warning.")
                        speech += "\n\n[MODERATOR WARNING: Portions of this speech contain fabricated facts or hallucinations that the agent failed to correct.]"
                    break

                repair_brief = build_repair_brief(
                    moderation_results,
                    verified_facts
                )

                print("🧠 Moderator feedback → re-planning with repair brief...\n")
                plan = agent.plan(
                    topic,
                    context,
                    evidence,
                    verified_facts.get_all(),
                    endpoint,
                    repair_brief=repair_brief
                )

                print("🧠 Regenerating speech...\n")
                speech = agent.speak(
                    topic,
                    context,
                    evidence,
                    plan,
                    hallucination_memory.get_all(),
                    verified_facts.get_all(),
                    last_speaker,
                    endpoint,
                    repair_brief=repair_brief
                )
                
                retries += 1

            ###################################################
            # SAVE
            ###################################################

            history.add_turn(agent.name, agent.side, speech)

            last_speaker = agent.name

            print(f"\nTurn {turn_counter} — {agent.name} ({agent.side})\n")
            print(speech)
            print()

            turn_counter += 1
            time.sleep(TURN_DELAY_SECONDS)

    print("\n🏁 Debate Finished\n")

    ###########################################################
    # JUDGE VERDICT
    ###########################################################

    transcript = history.get_full_transcript()

    if ENABLE_JUDGE:

        print("\n⚖️  Invoking Judge...\n")

        try:
            judge_result = judge_debate(
                topic,
                transcript,
                epistemic_tracker.get_data(),
                enable_moderator=enable_moderator,
                verified_facts=verified_facts.get_all()
            )

            verdict_text = judge_result.get("formatted", "")

            if verdict_text:
                transcript += "\n" + verdict_text
                print(verdict_text)

        except Exception as e:
            print("⚠ Judge error:", e)

    return transcript


###############################################################
# RUN DEBATE WITH LOGGING (FOR EVALUATION FRAMEWORK)
###############################################################

def run_debate_with_logging(topic, config_id="unknown",
                            agents_count=DEFAULT_AGENT_COUNT,
                            rounds=DEFAULT_ROUNDS,
                            enable_moderator=None,
                            output_dir="outputs",
                            event_callback=None):
    """
    Run a debate with full structured event logging.

    Identical to run_debate() but records all events into a
    DebateLogger for offline metric computation.

    Returns:
        Tuple (transcript_str, debate_log_dict)
    """

    from evaluation.logger import DebateLogger

    def emit(event_type, payload=None):
        if not event_callback:
            return
        try:
            event_callback(event_type, payload or {})
        except Exception as e:
            print("⚠ Live event callback error:", e)

    if enable_moderator is None:
        enable_moderator = ENABLE_MODERATOR

    logger = DebateLogger(topic, config_id, agents_count, rounds, enable_moderator)

    print("\n🎭 Debate Begins (with logging)\n")

    agents = create_agents(agents_count)
    history = DebateHistory()
    hallucination_memory = HallucinationMemory()
    verified_facts = VerifiedFacts()
    epistemic_tracker = EpistemicTracker()

    emit("run_started", {
        "topic": topic,
        "config_id": config_id,
        "agents_count": agents_count,
        "rounds": rounds,
        "enable_moderator": enable_moderator,
        "agents": [
            {
                "name": agent.name,
                "side": agent.side,
                "persona": agent.persona,
                "agent_id": agent.id,
            }
            for agent in agents
        ],
    })

    turn_counter = 1

    for r in range(rounds):

        print(f"\n====== ROUND {r+1} ======\n")
        emit("round_started", {
            "round": r + 1,
            "total_rounds": rounds,
        })
        last_speaker = "None"

        for agent in agents:

            endpoint = router.next_endpoint()
            agent.current_endpoint = endpoint

            print(f"{agent.name} using endpoint → {endpoint}")

            evidence = agent.gather_evidence(topic)
            context = history.get_context(verified_facts=verified_facts.get_all())

            emit("turn_started", {
                "round": r + 1,
                "turn": turn_counter,
                "agent": agent.name,
                "side": agent.side,
                "persona": agent.persona,
                "endpoint": endpoint,
                "last_speaker": last_speaker,
                "evidence_preview": evidence[:1500],
            })

            plan = agent.plan(
                topic, context, evidence,
                verified_facts.get_all(), endpoint
            )

            speech = agent.speak(
                topic, context, evidence, plan,
                hallucination_memory.get_all(),
                verified_facts.get_all(),
                last_speaker, endpoint
            )

            regenerate = False
            moderation_results = []
            max_retries = MAX_REPAIR_ATTEMPTS
            retries = 0
            repair_brief = None
            first_pass_contradicted = 0
            final_contradicted = 0

            while True:
                if enable_moderator:
                    print("🔎 Moderator evaluating claims...")
                    try:
                        moderation_results = moderate(speech, evidence_context=evidence)
                        current_contradicted = sum(
                            1 for item in moderation_results
                            if item.get("verdict") in {"CONTRADICTED", "OVERSTATED"}
                        )
                        if retries == 0:
                            first_pass_contradicted = current_contradicted
                        final_contradicted = current_contradicted
                        regenerate = process_moderation(
                            moderation_results,
                            hallucination_memory,
                            verified_facts,
                            epistemic_tracker,
                            agent.side
                        )
                    except Exception as e:
                        print("⚠ Moderator error:", e)
                        regenerate = False

                    if retries == 0:
                        # Log the original moderation result only on the first pass
                        logger.log_moderation(
                            agent.name, agent.side, r + 1, turn_counter,
                            moderation_results, regenerate
                        )
                        emit("moderation", {
                            "agent": agent.name,
                            "side": agent.side,
                            "round": r + 1,
                            "turn": turn_counter,
                            "claims_results": moderation_results,
                            "regeneration_triggered": regenerate,
                            "attempt": retries + 1,
                        })

                if not regenerate or retries >= max_retries:
                    if regenerate:
                        print(f"⚠ Agent {agent.name} failed to correct hallucinations after {max_retries} retries. Logging warning.")
                        speech += "\n\n[MODERATOR WARNING: Portions of this speech contain fabricated facts or hallucinations that the agent failed to correct.]"
                    break

                repair_brief = build_repair_brief(
                    moderation_results,
                    verified_facts
                )

                emit("repair_brief", {
                    "agent": agent.name,
                    "side": agent.side,
                    "round": r + 1,
                    "turn": turn_counter,
                    "repair_brief": repair_brief,
                    "retry_index": retries + 1,
                })

                print("🧠 Moderator feedback → re-planning with repair brief...\n")
                plan = agent.plan(
                    topic, context, evidence,
                    verified_facts.get_all(), endpoint,
                    repair_brief=repair_brief
                )

                print("🧠 Regenerating speech...\n")
                speech = agent.speak(
                    topic, context, evidence, plan,
                    hallucination_memory.get_all(),
                    verified_facts.get_all(),
                    last_speaker, endpoint,
                    repair_brief=repair_brief
                )

                retries += 1

            # Log speech
            logger.log_speech(
                agent.name, agent.side, r + 1, turn_counter,
                speech,
                endpoint=endpoint,
                was_regenerated=bool(retries),
                repair_mode_used=bool(retries),
                repair_brief_summary=summarize_repair_brief(repair_brief),
                initial_contradicted=first_pass_contradicted,
                final_contradicted=final_contradicted,
            )

            emit("speech_finalized", {
                "agent": agent.name,
                "side": agent.side,
                "round": r + 1,
                "turn": turn_counter,
                "speech": speech,
                "word_count": len(speech.split()) if speech else 0,
                "endpoint": endpoint,
                "was_regenerated": bool(retries),
                "repair_brief_summary": summarize_repair_brief(repair_brief),
                "initial_contradicted": first_pass_contradicted,
                "final_contradicted": final_contradicted,
            })

            # Log epistemic snapshot
            logger.log_epistemic_snapshot(
                r + 1, turn_counter, epistemic_tracker.get_data()
            )

            emit("memory_snapshot", {
                "round": r + 1,
                "turn": turn_counter,
                "hallucination_memory": hallucination_memory.get_all(),
                "verified_facts": verified_facts.get_all(),
                "epistemic": epistemic_tracker.get_data(),
            })

            history.add_turn(agent.name, agent.side, speech)
            last_speaker = agent.name

            print(f"\nTurn {turn_counter} — {agent.name} ({agent.side})\n")
            print(speech)
            print()

            turn_counter += 1
            time.sleep(TURN_DELAY_SECONDS)

    print("\n🏁 Debate Finished\n")

    transcript = history.get_full_transcript()

    if ENABLE_JUDGE:

        print("\n⚖️  Invoking Judge...\n")
        emit("judge_started", {"topic": topic})

        try:
            judge_result = judge_debate(
                topic,
                transcript,
                epistemic_tracker.get_data(),
                enable_moderator=enable_moderator,
                verified_facts=verified_facts.get_all(),
                event_callback=event_callback
            )

            logger.log_judge(judge_result)

            verdict_text = judge_result.get("formatted", "")

            if verdict_text:
                transcript += "\n" + verdict_text
                print(verdict_text)

        except Exception as e:
            print("⚠ Judge error:", e)
            emit("judge_error", {"error": str(e)})

    # Save log
    logger.log_final_output(config_id=config_id)
    log_path = logger.save(output_dir)

    emit("run_completed", {
        "transcript": transcript,
        "log": logger.get_log(),
        "log_path": log_path,
    })

    return transcript, logger.get_log()
