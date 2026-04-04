"""
Judge Agent for the Multi-Agent Debate System

Three-Phase Deliberation Pipeline:

    Phase 1 — Argument Extraction & Mapping
        Extract all distinct arguments made by each side.
        Track which arguments were rebutted vs. stood unchallenged.

    Phase 2 — Multi-Criteria Scoring
        Score each side across 5 weighted dimensions.

    Phase 3 — Verdict Synthesis
        Combine scorecard + argument map + epistemic data into verdict.

    Phase 4 — Best Debater Analysis
        Analyze individual agents to crown the best overall debater.

    Phase 5 — Final Winning Speech Synthesis
        Generate a single 'golden' speech integrating the winning side's
        best points, evidence, and rebuttals.

    Phase 2 — Multi-Criteria Scoring
        Score each side across 5 weighted dimensions:
        1. Logical Coherence        (25%)
        2. Evidence Quality          (25%)
        3. Rebuttal Effectiveness    (20%)
        4. Argument Diversity        (15%)
        5. Persuasive Impact         (15%)

    Phase 3 — Verdict Synthesis
        Combine scorecard + argument map + epistemic data
        into a final, reasoned verdict.

Design Rationale:
    The verdict is NOT a single-shot LLM opinion.
    It is a structured, auditable decision with a transparent
    reasoning trail — suitable for research publication.
"""

from llm.model_client import safe_generate
from config.settings import JUDGE_TEMPERATURE, MODEL_URL
from debate.agents import DebateAgent, AFFIRMATIVE_PERSONAS, NEGATIVE_PERSONAS


###############################################################
# PHASE 1 — ARGUMENT EXTRACTION
###############################################################

def extract_arguments(transcript, endpoint):
    """
    Extract and catalog every distinct argument made
    by each side from the full debate transcript.

    Returns the raw LLM argument map text.
    """

    prompt = f"""
You are an expert debate analyst performing ARGUMENT EXTRACTION.

Read the full debate transcript below and produce a structured
catalog of every distinct argument made by each side.

For EACH argument you must record:
- The argument itself (one sentence summary)
- Which agent made it (agent name)
- Whether it was rebutted by the opposing side (YES/NO)
- If rebutted, how effectively (STRONG REBUTTAL / WEAK REBUTTAL / DEFLECTED)
- Whether the argument was supported by cited evidence (YES/NO)

Format your output EXACTLY as follows:

=== AFFIRMATIVE ARGUMENTS ===
1. [Argument summary]
   - Agent: [name]
   - Evidence cited: [YES/NO]
   - Rebutted by opponent: [YES/NO]
   - Rebuttal strength: [STRONG/WEAK/DEFLECTED/N/A]

2. [next argument...]

=== NEGATIVE ARGUMENTS ===
1. [Argument summary]
   - Agent: [name]
   - Evidence cited: [YES/NO]
   - Rebutted by opponent: [YES/NO]
   - Rebuttal strength: [STRONG/WEAK/DEFLECTED/N/A]

=== UNREBUTTED ARGUMENTS ===
List arguments from either side that the opposing side
never addressed or countered:

1. [Side] — [Argument summary]

RULES:
- Be exhaustive. Every distinct argument must be captured.
- Merge near-duplicate arguments into one entry.
- Do NOT invent arguments not present in the transcript.
- Do NOT evaluate quality yet — just catalog.

DEBATE TRANSCRIPT:
{transcript}
"""

    return safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=JUDGE_TEMPERATURE,
        min_words=140,
        min_sentences=4
    )


###############################################################
# PHASE 2 — MULTI-CRITERIA SCORING
###############################################################

def score_debate(transcript, argument_map, epistemic_data, endpoint, moderation_active=True):
    """
    Score each side across 5 weighted criteria on a 1–10 scale.

    Uses the argument map from Phase 1 and the epistemic data
    from the moderator as grounding evidence.

    Returns the raw LLM scorecard text.
    """

    prompt = f"""
You are an expert debate adjudicator performing MULTI-CRITERIA SCORING.

You have access to:
1. A structured argument map (extracted in a prior analysis step)
2. Epistemic integrity data from an independent fact-checking moderator

Your task is to score EACH side (AFFIRMATIVE and NEGATIVE) on the
following 5 criteria, using a 1–10 integer scale.

SCORING CRITERIA:

1. LOGICAL COHERENCE (Weight: 25%)
   Does the side construct valid reasoning chains?
   Are there internal contradictions?
   Do conclusions follow from premises?
   Score 1 = riddled with fallacies, 10 = airtight logic throughout

2. EVIDENCE QUALITY (Weight: 25%)
   Does the side properly cite evidence from the evidence block?
   Are factual claims grounded in the provided sources?
   Factor in the EPISTEMIC DATA below — sides with more
   CONTRADICTED claims MUST score lower here.
   Score 1 = fabricated/unsupported claims, 10 = every claim well-sourced

3. REBUTTAL EFFECTIVENESS (Weight: 20%)
   Does the side directly address and counter opposing arguments?
   Are rebuttals substantive or superficial?
   Check the UNREBUTTED ARGUMENTS section — a side that
   left many opposing arguments unchallenged scores lower.
   Score 1 = ignored opponent entirely, 10 = dismantled every opposing point

4. ARGUMENT DIVERSITY (Weight: 15%)
   Does the side present multiple distinct angles and perspectives?
   Or does it repeat the same point in different words?
   Score 1 = single repeated idea, 10 = rich multi-faceted argumentation

5. PERSUASIVE IMPACT (Weight: 15%)
   Is the rhetoric compelling and clear?
   Do the speeches build to strong conclusions?
   Score 1 = unconvincing/rambling, 10 = powerfully persuasive

EPISTEMIC INTEGRITY DATA (from independent fact-checking moderator):

AFFIRMATIVE side:
- Claims SUPPORTED by evidence:    {epistemic_data.get('aff_supported', 0)}
- Claims CONTRADICTED by evidence: {epistemic_data.get('aff_contradicted', 0)}
- Claims OVERSTATED by evidence:   {epistemic_data.get('aff_overstated', 0)}
- Claims MIXED evidence:           {epistemic_data.get('aff_mixed', 0)}
- Claims UNVERIFIABLE:             {epistemic_data.get('aff_unverifiable', 0)}

NEGATIVE side:
- Claims SUPPORTED by evidence:    {epistemic_data.get('neg_supported', 0)}
- Claims CONTRADICTED by evidence: {epistemic_data.get('neg_contradicted', 0)}
- Claims OVERSTATED by evidence:   {epistemic_data.get('neg_overstated', 0)}
- Claims MIXED evidence:           {epistemic_data.get('neg_mixed', 0)}
- Claims UNVERIFIABLE:             {epistemic_data.get('neg_unverifiable', 0)}

IMPORTANT: The epistemic data is OBJECTIVE GROUND TRUTH from an
independent verification system. A side with more CONTRADICTED claims
has demonstrably weaker factual integrity. You MUST factor this in.
If moderation was not active for this run, the absence of contradicted
claims does NOT mean the side was factually clean. In that case, treat
the epistemic data as unavailable rather than favorable.

FORMAT YOUR OUTPUT EXACTLY AS:

=== SCORECARD ===

AFFIRMATIVE:
1. Logical Coherence:       [score]/10 — [one-line justification]
2. Evidence Quality:         [score]/10 — [one-line justification]
3. Rebuttal Effectiveness:  [score]/10 — [one-line justification]
4. Argument Diversity:       [score]/10 — [one-line justification]
5. Persuasive Impact:        [score]/10 — [one-line justification]

NEGATIVE:
1. Logical Coherence:       [score]/10 — [one-line justification]
2. Evidence Quality:         [score]/10 — [one-line justification]
3. Rebuttal Effectiveness:  [score]/10 — [one-line justification]
4. Argument Diversity:       [score]/10 — [one-line justification]
5. Persuasive Impact:        [score]/10 — [one-line justification]

=== WEIGHTED TOTALS ===
AFFIRMATIVE: [weighted total]/10
NEGATIVE:    [weighted total]/10

Show your weighted calculation for each side.

ARGUMENT MAP:
{argument_map}
"""

    return safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=JUDGE_TEMPERATURE,
        min_words=180,
        min_sentences=6
    )


###############################################################
# PHASE 3 — VERDICT SYNTHESIS
###############################################################

def render_verdict(scorecard, argument_map, epistemic_data, endpoint, moderation_active=True):
    """
    Synthesize the final verdict from the scorecard,
    argument map, and epistemic data.

    Returns the raw LLM verdict text.
    """

    prompt = f"""
You are the FINAL ADJUDICATOR of a formal debate.

You have completed a rigorous multi-phase analysis:
1. You extracted and mapped every argument from both sides.
2. You scored both sides across 5 weighted criteria.
3. You now must deliver the FINAL VERDICT.

Your verdict must be LOGICAL, EVIDENCE-GROUNDED, and DEFENSIBLE.

AVAILABLE EVIDENCE:

Scorecard:
{scorecard}

Argument Map:
{argument_map}

Epistemic Data (objective fact-check results):
- AFFIRMATIVE: {epistemic_data.get('aff_supported', 0)} supported,
  {epistemic_data.get('aff_contradicted', 0)} contradicted,
  {epistemic_data.get('aff_overstated', 0)} overstated,
  {epistemic_data.get('aff_mixed', 0)} mixed,
  {epistemic_data.get('aff_unverifiable', 0)} unverifiable
- NEGATIVE: {epistemic_data.get('neg_supported', 0)} supported,
  {epistemic_data.get('neg_contradicted', 0)} contradicted,
  {epistemic_data.get('neg_overstated', 0)} overstated,
  {epistemic_data.get('neg_mixed', 0)} mixed,
  {epistemic_data.get('neg_unverifiable', 0)} unverifiable

Moderation active for this run: {"YES" if moderation_active else "NO"}

DELIVER YOUR VERDICT IN THE FOLLOWING FORMAT:

════════════════════════════════════════════════════════════════
                     JUDGE'S FINAL VERDICT
════════════════════════════════════════════════════════════════

WINNER: [AFFIRMATIVE / NEGATIVE]

WINNING MARGIN: [NARROW / MODERATE / DECISIVE]

────────────────────────────────────────────────────────────────
WHY THE WINNING SIDE WON:
────────────────────────────────────────────────────────────────

[Write 3-5 paragraphs explaining exactly WHY this side won.
Reference specific arguments they made, their evidence usage,
the strength of their rebuttals, and their epistemic integrity.
Each reason must be traceable to the scorecard or argument map.
Do NOT make vague statements — be specific and cite examples.]

────────────────────────────────────────────────────────────────
WHY THE LOSING SIDE LOST:
────────────────────────────────────────────────────────────────

[Write 3-5 paragraphs explaining WHY this side lost.
Identify their weakest arguments, failed rebuttals,
factual inaccuracies (from epistemic data), and logical gaps.
Again, be specific — point to exact arguments or claims.]

────────────────────────────────────────────────────────────────
KEY TURNING POINTS:
────────────────────────────────────────────────────────────────

[Identify 2-3 critical moments in the debate that most
influenced the outcome. These could be particularly strong
arguments, devastating rebuttals, or exposed factual errors.]

────────────────────────────────────────────────────────────────
EPISTEMIC INTEGRITY ASSESSMENT:
────────────────────────────────────────────────────────────────

[Summarize how each side performed in terms of factual accuracy
based on the moderator's independent verification results.
State which side had better factual grounding and by how much.]

════════════════════════════════════════════════════════════════

RULES:
- Your verdict MUST be consistent with the scorecard totals.
  If the scorecard shows Side A ahead, Side A must win.
- Every claim in your reasoning must be traceable to the
  argument map, scorecard, or epistemic data.
- Do NOT introduce new information or personal opinions.
- Be analytical, not emotional.
- Write as if this verdict will be published in a research paper.
"""

    return safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=JUDGE_TEMPERATURE,
        min_words=220,
        min_sentences=8
    )


###############################################################
# PHASE 4 — BEST DEBATER ANALYSIS
###############################################################

def declare_best_debater(transcript, argument_map, scorecard, endpoint):
    """
    Analyzes the performance of individual agents across both sides
    and crowns a single 'Best Debater'.

    Returns the raw LLM analysis text.
    """

    prompt = f"""
You are the FINAL ADJUDICATOR of a formal debate.

Your task is to identify the single BEST DEBATER (e.g., AFF-1, NEG-2) from the debate.

AVAILABLE EVIDENCE:

Scorecard:
{scorecard}

Argument Map:
{argument_map}

DELIVER YOUR ANALYSIS IN THE FOLLOWING FORMAT:

════════════════════════════════════════════════════════════════
                     BEST DEBATER AWARD
════════════════════════════════════════════════════════════════

BEST DEBATER: [Agent Name, e.g., AFF-1 or NEG-2]

────────────────────────────────────────────────────────────────
WHY THEY STOOD OUT:
────────────────────────────────────────────────────────────────

[Write 2-3 paragraphs explaining exactly why this specific agent 
was the best overall debater. Reference specific arguments they made,
their use of evidence, and the strength of their rebuttals.
Do NOT make vague statements — be specific and cite examples from their speeches.]
════════════════════════════════════════════════════════════════
"""

    return safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=JUDGE_TEMPERATURE,
        min_words=120,
        min_sentences=4
    )


###############################################################
# PHASE 5 — STRONG POINT EXTRACTION
###############################################################

def detect_winning_side(verdict):
    upper = (verdict or "").upper()
    if "WINNER: AFFIRMATIVE" in upper:
        return "AFFIRMATIVE"
    if "WINNER: NEGATIVE" in upper:
        return "NEGATIVE"
    return "AFFIRMATIVE"


def _extract_section(text, section_name):
    text = text or ""
    marker = f"=== {section_name} ==="
    if marker not in text:
        return ""
    tail = text.split(marker, 1)[1]
    lines = []
    for line in tail.splitlines():
        if line.strip().startswith("==="):
            break
        lines.append(line)
    return "\n".join(lines).strip()


def _compact_lines(text, max_lines=6, max_chars=1800):
    if not text:
        return "None"
    lines = []
    total = 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if total + len(line) > max_chars:
            break
        lines.append(line)
        total += len(line)
        if len(lines) >= max_lines:
            break
    return "\n".join(lines) if lines else "None"


def _build_fallback_golden_speech(topic, winning_side, extracted_points, verified_facts):
    takeaways = _extract_section(extracted_points, "WINNING-SIDE CORE TAKEAWAYS")
    takeaway_lines = [
        line.strip("- ").strip()
        for line in takeaways.splitlines()
        if line.strip()
    ][:4]
    fact_lines = [fact.strip() for fact in (verified_facts or []) if fact.strip()][:3]

    blocks = [
        f"On the motion \"{topic},\" the {winning_side.lower()} side emerges stronger based on the debate's most defensible arguments.",
    ]

    for line in takeaway_lines:
        blocks.append(line)

    if fact_lines:
        blocks.append("The most reliable factual anchors preserved by the moderator were:")
        for fact in fact_lines:
            blocks.append(f"- {fact}")

    blocks.append(
        "Taken together, these points form the clearest and most defensible final case available from the debate."
    )

    return "\n\n".join(blocks)


def extract_strong_points(argument_map, verdict, transcript, endpoint, verified_facts=None):
    """
    Distill the most persuasive, evidence-linked points from the debate.

    The extractor keeps only high-signal material for the final synthesizer:
    strong factual points, strong rebuttals, and strong reasoning/framing.
    """

    prompt = f"""
You are a post-debate POINT EXTRACTOR.

Your job is to read the completed debate and distill only the strongest,
most impressive, most reusable points from it. Extract points irrespective
of side first, then indicate which side each point came from.

SOURCE MATERIAL

Judge verdict:
{verdict}

Argument map:
{argument_map}

Debate transcript:
{transcript}

Verified facts approved by the moderator:
{chr(10).join(verified_facts or []) if verified_facts else "None"}

OUTPUT FORMAT

=== STRONG FACTUAL POINTS ===
1. [Side] | [Agent] | [Claim in one sentence]
   - Why it mattered: [one sentence]
   - Evidence IDs mentioned: [IDs or NONE]
   - Reuse guidance: [KEEP / KEEP WITH CAUTION / DO NOT REUSE]

=== STRONG REBUTTALS ===
1. [Side] | [Agent] | [Rebuttal in one sentence]
   - What it answered: [one sentence]
   - Evidence IDs mentioned: [IDs or NONE]
   - Reuse guidance: [KEEP / KEEP WITH CAUTION / DO NOT REUSE]

=== STRONG REASONING / FRAMING POINTS ===
1. [Side] | [Agent] | [Reasoning point in one sentence]
   - Why it mattered: [one sentence]
   - Reuse guidance: [KEEP / KEEP WITH CAUTION / DO NOT REUSE]

=== WINNING-SIDE CORE TAKEAWAYS ===
List 4-6 points from the winning side only that deserve to survive into the final speech.
Each line must be concise and directly reusable by a final speechwriter.

RULES
- Prefer precision over coverage.
- Keep only points that were actually strong in the debate.
- Prefer points that are either directly supported in the debate evidence or already approved in the verified facts list.
- If a point sounded good but lacked evidence, mark it KEEP WITH CAUTION.
- If a point was clearly weak, overstated, or unsupported, mark DO NOT REUSE.
- Do not invent evidence IDs or arguments not present in the debate.
"""

    return safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=JUDGE_TEMPERATURE,
        min_words=160,
        min_sentences=6
    )


###############################################################
# PHASE 6 — FINAL WINNING SPEECH SYNTHESIS
###############################################################

def generate_final_winning_speech(topic, argument_map, verdict, transcript, extracted_points,
                                  endpoint, enable_moderator=False, verified_facts=None,
                                  event_callback=None):
    """
    Constructs a definitive 'golden' speech for the winning side,
    integrating all their best points and rebuttals.

    Returns the raw LLM speech text.
    """

    max_retries = 2
    retries = 0
    hallucinations_to_avoid = []
    winning_side = detect_winning_side(verdict)
    persona_pool = AFFIRMATIVE_PERSONAS if winning_side == "AFFIRMATIVE" else NEGATIVE_PERSONAS
    synthesis_agent = DebateAgent(
        1,
        winning_side,
        persona_pool[0]
    )
    synthesis_evidence = synthesis_agent.gather_evidence(topic)
    winning_takeaways = _compact_lines(
        _extract_section(extracted_points, "WINNING-SIDE CORE TAKEAWAYS"),
        max_lines=6,
        max_chars=1400
    )
    strong_rebuttals = _compact_lines(
        _extract_section(extracted_points, "STRONG REBUTTALS"),
        max_lines=4,
        max_chars=1200
    )
    compact_verified_facts = _compact_lines(
        "\n".join(verified_facts or []),
        max_lines=6,
        max_chars=900
    )
    compact_evidence = _compact_lines(
        synthesis_evidence,
        max_lines=5,
        max_chars=2600
    )

    def emit(event_type, payload=None):
        if not event_callback:
            return
        try:
            event_callback(event_type, payload or {})
        except Exception as e:
            print("⚠ Judge live event callback error:", e)

    def build_prompt(lightweight=False):
        avoid_section = ""
        if hallucinations_to_avoid:
            avoid_section = "\nUnsafe claims from prior failed drafts:\n" + "\n".join(hallucinations_to_avoid[:6]) + "\n"

        if lightweight:
            return f"""
You are writing the final best speech after a debate.

Topic:
{topic}

Winning side:
{winning_side}

Winning-side takeaways:
{winning_takeaways}

Best rebuttals to preserve:
{strong_rebuttals}

Verified facts:
{compact_verified_facts}

Evidence:
{compact_evidence}

{avoid_section}

Write one concise but persuasive final speech for the winning side.
- Use only claims supported by the verified facts or evidence.
- Cite evidence IDs when using evidence.
- If support is weak, use cautious language.
- Output only the speech.
"""

        return f"""
You are the same style of expert single-agent retrieval baseline model, but now you have also received a post-debate extract of the strongest points.

Your task is NOT to act like a judge. Your task is to write the single best final answer after learning from the full debate.

AVAILABLE MEMORY

Debate topic:
{topic}

Winning side:
{winning_side}

Winning-side core takeaways:
{winning_takeaways}

Strong rebuttals worth preserving:
{strong_rebuttals}

Moderator-approved verified facts:
{compact_verified_facts}

Fresh retrieval evidence available to you:
{compact_evidence}

{avoid_section}

INSTRUCTIONS
1. Write one polished final speech from the perspective of the winning side.
2. Treat the strong point extract as distilled debate memory. Use it selectively:
   - prioritize the winning-side core takeaways
   - carry forward the strongest rebuttals
   - ignore weak, repetitive, or unsupported debate clutter
3. Treat the moderator-approved verified facts as the safest factual anchors.
4. Use the fresh retrieval evidence as the grounding source for all other factual claims.
5. Every factual claim must be supported by the retrieval evidence or by the verified facts list and cite evidence IDs like [WEB-1], [WIKI-1], or [PAPER-1] when taken from evidence.
6. If a point extract idea lacks support, convert it into cautious reasoning instead of a factual assertion.
7. Prefer fewer stronger factual claims and precise rebuttal over broad rhetoric.
8. Sound like a strong single final response, not a judge report.
9. Output only the final speech text.
"""

    baseline_endpoint = MODEL_URL

    def try_generate(prompt, min_words, min_sentences, lightweight=False):
        speech = safe_generate(
            prompt,
            endpoint=baseline_endpoint,
            temperature=JUDGE_TEMPERATURE,
            min_words=min_words,
            min_sentences=min_sentences
        )
        if speech.strip() and lightweight:
            emit("judge_phase", {
                "phase": "golden_speech",
                "status": "degraded_mode",
                "endpoint": baseline_endpoint,
            })
        return speech

    while True:
        golden_speech = try_generate(
            build_prompt(lightweight=False),
            min_words=220,
            min_sentences=6
        )

        if not golden_speech.strip():
            golden_speech = try_generate(
                build_prompt(lightweight=True),
                min_words=150,
                min_sentences=4,
                lightweight=True
            )

        if not golden_speech.strip():
            fallback = _build_fallback_golden_speech(
                topic,
                winning_side,
                extracted_points,
                verified_facts
            )
            return fallback, compact_evidence

        if not enable_moderator:
            return golden_speech, compact_evidence

        from moderation.moderator import moderate
        print("\n🔎 Judge Golden Speech is being audited by Moderator...")
        try:
            results = moderate(golden_speech, evidence_context=compact_evidence)
            failed_claims = [
                r["claim"] for r in results
                if r["verdict"] in {"CONTRADICTED", "OVERSTATED"}
            ]

            if not failed_claims:
                print("✅ Judge passed audit.")
                return golden_speech, compact_evidence

            print(f"⚠ Judge hallucinated {len(failed_claims)} claims in the Golden Speech. Forcing rewrite...")
            emit("judge_phase", {
                "phase": "golden_speech_audit",
                "status": "retry",
                "failed_claims": failed_claims,
                "moderation_results": results,
            })
            hallucinations_to_avoid.extend(failed_claims)

        except Exception as e:
            print("⚠ Moderator audit failed:", e)
            return golden_speech, compact_evidence

        if retries >= max_retries:
            print(f"⚠ Judge failed audit {max_retries} times. Appending warning to transcript.")
            golden_speech += "\n\n[MODERATOR WARNING: Portions of this synthesized speech contain fabricated facts or hallucinations.]"
            return golden_speech, compact_evidence

        retries += 1

    return golden_speech, compact_evidence


###############################################################
# PUBLIC ENTRY POINT
###############################################################

def judge_debate(topic, transcript, epistemic_data, enable_moderator=False, verified_facts=None,
                 event_callback=None):
    """
    Run the full six-phase judge deliberation pipeline.

    Args:
        transcript:     Full debate transcript string
        epistemic_data: Dict with per-side moderator verdict counts
                        Keys: aff_supported, aff_contradicted,
                              aff_mixed, aff_unverifiable,
                              neg_supported, neg_contradicted,
                              neg_mixed, neg_unverifiable

    Returns:
        Dict with keys: argument_map, scorecard, verdict, extracted_points, golden_speech, formatted
    """

    def emit(event_type, payload=None):
        if not event_callback:
            return
        try:
            event_callback(event_type, payload or {})
        except Exception as e:
            print("⚠ Judge live event callback error:", e)

    ###########################################################
    # PHASE 1 — ARGUMENT EXTRACTION
    ###########################################################

    from core.router import router
    
    endpoint_p1 = router.next_endpoint()
    print(f"\n⚖️  JUDGE — Phase 1: Extracting arguments... (via {endpoint_p1})\n")
    emit("judge_phase", {
        "phase": "argument_map",
        "status": "started",
    })

    argument_map = extract_arguments(transcript, endpoint_p1)

    if not argument_map:
        print("⚠ Judge failed to extract arguments.")
        argument_map = "Argument extraction failed — proceeding with transcript only."

    print("✅ Argument map complete.\n")
    emit("judge_phase", {
        "phase": "argument_map",
        "status": "completed",
        "content": argument_map,
    })

    ###########################################################
    # PHASE 2 — MULTI-CRITERIA SCORING
    ###########################################################

    endpoint_p2 = router.next_endpoint()
    print(f"⚖️  JUDGE — Phase 2: Scoring debate... (via {endpoint_p2})\n")
    emit("judge_phase", {
        "phase": "scorecard",
        "status": "started",
    })

    scorecard = score_debate(
        transcript,
        argument_map,
        epistemic_data,
        endpoint_p2,
        moderation_active=enable_moderator
    )

    if not scorecard:
        print("⚠ Judge failed to produce scorecard.")
        scorecard = "Scorecard generation failed — proceeding with argument map only."

    print("✅ Scorecard complete.\n")
    emit("judge_phase", {
        "phase": "scorecard",
        "status": "completed",
        "content": scorecard,
    })

    ###########################################################
    # PHASE 3 — VERDICT SYNTHESIS
    ###########################################################

    endpoint_p3 = router.next_endpoint()
    print(f"⚖️  JUDGE — Phase 3: Rendering final verdict... (via {endpoint_p3})\n")
    emit("judge_phase", {
        "phase": "verdict",
        "status": "started",
    })

    verdict = render_verdict(
        scorecard,
        argument_map,
        epistemic_data,
        endpoint_p3,
        moderation_active=enable_moderator
    )

    if not verdict:
        print("⚠ Judge failed to render verdict.")
        verdict = "Verdict generation failed."

    print("✅ Verdict complete.\n")
    emit("judge_phase", {
        "phase": "verdict",
        "status": "completed",
        "content": verdict,
    })

    ###########################################################
    # PHASE 4 — BEST DEBATER ANALYSIS
    ###########################################################

    endpoint_p4 = router.next_endpoint()
    print(f"⚖️  JUDGE — Phase 4: Selecting Best Debater... (via {endpoint_p4})\n")
    emit("judge_phase", {
        "phase": "best_debater",
        "status": "started",
    })

    best_debater = declare_best_debater(
        transcript,
        argument_map,
        scorecard,
        endpoint_p4
    )

    if not best_debater:
        print("⚠ Judge failed to select Best Debater.")
        best_debater = "Best Debater selection failed."

    print("✅ Best Debater complete.\n")
    emit("judge_phase", {
        "phase": "best_debater",
        "status": "completed",
        "content": best_debater,
    })

    ###########################################################
    # PHASE 5 — STRONG POINT EXTRACTION
    ###########################################################

    endpoint_p5 = router.next_endpoint()
    print(f"⚖️  JUDGE — Phase 5: Extracting strong points... (via {endpoint_p5})\n")
    emit("judge_phase", {
        "phase": "extracted_points",
        "status": "started",
    })

    extracted_points = extract_strong_points(
        argument_map,
        verdict,
        transcript,
        endpoint_p5,
        verified_facts=verified_facts
    )

    if not extracted_points:
        print("⚠ Judge failed to extract strong points.")
        extracted_points = "Point extraction failed."

    print("✅ Strong point extraction complete.\n")
    emit("judge_phase", {
        "phase": "extracted_points",
        "status": "completed",
        "content": extracted_points,
    })

    ###########################################################
    # PHASE 6 — FINAL WINNING SPEECH SYNTHESIS
    ###########################################################

    endpoint_p6 = router.next_endpoint()
    print(f"⚖️  JUDGE — Phase 6: Synthesizing Golden Speech... (via {endpoint_p6})\n")
    emit("judge_phase", {
        "phase": "golden_speech",
        "status": "started",
    })

    golden_speech, synthesis_evidence = generate_final_winning_speech(
        topic,
        argument_map,
        verdict,
        transcript,
        extracted_points,
        endpoint_p6,
        enable_moderator=enable_moderator,
        verified_facts=verified_facts,
        event_callback=event_callback
    )

    if not golden_speech:
        print("⚠ Judge failed to synthesize Golden Speech.")
        golden_speech = _build_fallback_golden_speech(
            topic,
            detect_winning_side(verdict),
            extracted_points,
            verified_facts
        )

    print("✅ Golden Speech complete.\n")
    emit("judge_phase", {
        "phase": "golden_speech",
        "status": "completed",
        "content": golden_speech,
        "synthesis_evidence": synthesis_evidence,
    })

    ###########################################################
    # ASSEMBLE RESULT
    ###########################################################

    formatted = format_verdict(
        argument_map,
        scorecard,
        verdict,
        best_debater,
        extracted_points,
        golden_speech
    )

    return {
        "argument_map": argument_map,
        "scorecard": scorecard,
        "verdict": verdict,
        "best_debater": best_debater,
        "extracted_points": extracted_points,
        "synthesis_evidence": synthesis_evidence,
        "golden_speech": golden_speech,
        "formatted": formatted
    }


###############################################################
# FORMAT VERDICT FOR TRANSCRIPT
###############################################################

def format_verdict(argument_map, scorecard, verdict, best_debater, extracted_points, golden_speech):
    """
    Combine all judge outputs into a single formatted
    string suitable for appending to the debate transcript.
    """

    sections = []

    sections.append("\n" + "=" * 60)
    sections.append("             JUDGE DELIBERATION REPORT")
    sections.append("=" * 60)

    sections.append("\n" + "-" * 60)
    sections.append("  PHASE 1: ARGUMENT MAP")
    sections.append("-" * 60)
    sections.append(argument_map)

    sections.append("\n" + "-" * 60)
    sections.append("  PHASE 2: MULTI-CRITERIA SCORECARD")
    sections.append("-" * 60)
    sections.append(scorecard)

    sections.append("\n" + "-" * 60)
    sections.append("  PHASE 3: FINAL VERDICT")
    sections.append("-" * 60)
    sections.append(verdict)

    sections.append("\n" + "-" * 60)
    sections.append("  PHASE 4: BEST DEBATER")
    sections.append("-" * 60)
    sections.append(best_debater)

    sections.append("\n" + "-" * 60)
    sections.append("  PHASE 5: STRONG POINT EXTRACTION")
    sections.append("-" * 60)
    sections.append(extracted_points)

    sections.append("\n" + "-" * 60)
    sections.append("  PHASE 6: FINAL SYNTHESIZED GOLDEN SPEECH")
    sections.append("-" * 60)
    sections.append(golden_speech)

    sections.append("\n" + "=" * 60)
    sections.append("          END OF JUDGE DELIBERATION")
    sections.append("=" * 60 + "\n")

    return "\n".join(sections)
