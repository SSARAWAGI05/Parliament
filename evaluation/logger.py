"""
Debate Logger — Structured Event Recording

Records every event during a debate into a structured JSON log
for offline metric computation. Non-intrusive: does not modify
any debate logic, only observes.

Events recorded:
    - Debate metadata (topic, config, agents, rounds, timestamps)
    - Speech events (agent, side, round, turn, text, word count)
    - Moderation events (claims, verdicts, regeneration triggers)
    - Epistemic snapshots (cumulative fact-check tallies per turn)
    - Judge events (argument map, scorecard, verdict, best debater, golden speech)
"""

import os
import json
import time
from datetime import datetime

from evaluation.final_output import attach_final_output


class DebateLogger:
    """
    Structured event logger for a single debate run.
    Collects all data needed for offline metric computation.
    """

    def __init__(self, topic, config_id, agents_count, rounds, enable_moderator):
        """
        Initialize a new debate log.

        Args:
            topic:            Debate topic string
            config_id:        Configuration identifier (e.g., 'multi_mod')
            agents_count:     Number of agents in the debate
            rounds:           Number of debate rounds
            enable_moderator: Whether the moderator is active
        """

        self.log = {
            "metadata": {
                "topic": topic,
                "config_id": config_id,
                "agents_count": agents_count,
                "rounds": rounds,
                "enable_moderator": enable_moderator,
                "started_at": datetime.now().isoformat(),
                "finished_at": None,
                "wall_clock_seconds": None,
            },
            "speeches": [],
            "moderation_events": [],
            "epistemic_snapshots": [],
            "judge": None,
            "baseline_evidence": "",
            "final_output": None,
            "posthoc_factcheck": None,
        }

        self._start_time = time.time()
        self._current_round = 0
        self._current_turn = 0

    ###############################################################
    # SPEECH LOGGING
    ###############################################################

    def log_speech(self, agent_name, side, round_num, turn_num, speech_text,
                   endpoint=None, was_regenerated=False,
                   repair_mode_used=False, repair_brief_summary=None,
                   initial_contradicted=0, final_contradicted=0):
        """
        Record a finalized speech.
        """

        self._current_round = round_num
        self._current_turn = turn_num

        self.log["speeches"].append({
            "agent": agent_name,
            "side": side,
            "round": round_num,
            "turn": turn_num,
            "text": speech_text,
            "word_count": len(speech_text.split()) if speech_text else 0,
            "endpoint": endpoint,
            "was_regenerated": was_regenerated,
            "repair_mode_used": repair_mode_used,
            "repair_brief_summary": repair_brief_summary or {},
            "initial_contradicted": initial_contradicted,
            "final_contradicted": final_contradicted,
            "timestamp": datetime.now().isoformat(),
        })

    ###############################################################
    # MODERATION LOGGING
    ###############################################################

    def log_moderation(self, agent_name, side, round_num, turn_num,
                       claims_results, regeneration_triggered):
        """
        Record moderation results for a speech.

        Args:
            claims_results:        List of dicts from moderator (claim, verdict, confidence, ...)
            regeneration_triggered: Whether the speech was regenerated
        """

        supported = 0
        contradicted = 0
        mixed = 0
        unverifiable = 0
        overstated = 0

        claim_details = []

        for r in (claims_results or []):
            verdict = r.get("verdict", "UNVERIFIABLE")

            if verdict == "SUPPORTED":
                supported += 1
            elif verdict == "CONTRADICTED":
                contradicted += 1
            elif verdict == "OVERSTATED":
                overstated += 1
            elif verdict == "MIXED":
                mixed += 1
            else:
                unverifiable += 1

            claim_details.append({
                "claim": r.get("claim", ""),
                "verdict": verdict,
                "confidence": r.get("confidence", 0),
                "epistemic_score": r.get("epistemic_score", 0),
            })

        self.log["moderation_events"].append({
            "agent": agent_name,
            "side": side,
            "round": round_num,
            "turn": turn_num,
            "claims_checked": len(claim_details),
            "supported": supported,
            "contradicted": contradicted,
            "overstated": overstated,
            "mixed": mixed,
            "unverifiable": unverifiable,
            "regeneration_triggered": regeneration_triggered,
            "claim_details": claim_details,
            "timestamp": datetime.now().isoformat(),
        })

    ###############################################################
    # EPISTEMIC SNAPSHOT
    ###############################################################

    def log_epistemic_snapshot(self, round_num, turn_num, epistemic_data):
        """
        Record a cumulative epistemic state snapshot.
        """

        self.log["epistemic_snapshots"].append({
            "round": round_num,
            "turn": turn_num,
            "data": dict(epistemic_data),
            "timestamp": datetime.now().isoformat(),
        })

    ###############################################################
    # JUDGE LOGGING
    ###############################################################

    def log_judge(self, judge_result):
        """
        Record the full judge output.
        """

        self.log["judge"] = {
            "argument_map": judge_result.get("argument_map", ""),
            "scorecard": judge_result.get("scorecard", ""),
            "verdict": judge_result.get("verdict", ""),
            "best_debater": judge_result.get("best_debater", ""),
            "extracted_points": judge_result.get("extracted_points", ""),
            "synthesis_evidence": judge_result.get("synthesis_evidence", ""),
            "golden_speech": judge_result.get("golden_speech", ""),
            "timestamp": datetime.now().isoformat(),
        }

    def log_baseline_evidence(self, evidence_text):
        """
        Persist the evidence context used by a single-agent baseline output.
        """

        self.log["baseline_evidence"] = evidence_text or ""

    def log_final_output(self, config_id=None):
        """
        Attach the standardized final output record to the log.
        """

        attach_final_output(self.log, config_id=config_id)

    def log_posthoc_factcheck(self, result):
        """
        Persist post-hoc fact-check metrics on the log.
        """

        self.log["posthoc_factcheck"] = result

    ###############################################################
    # FINALIZE AND SAVE
    ###############################################################

    def finalize(self):
        """
        Mark the debate as finished and compute wall clock time.
        """

        self.log["metadata"]["finished_at"] = datetime.now().isoformat()
        self.log["metadata"]["wall_clock_seconds"] = round(
            time.time() - self._start_time, 2
        )

    def save(self, output_dir):
        """
        Save the structured log to a JSON file.

        Args:
            output_dir: Directory to save the log file into

        Returns:
            Path to the saved log file
        """

        self.finalize()
        if not self.log.get("final_output"):
            self.log_final_output(self.log["metadata"].get("config_id"))

        logs_dir = os.path.join(output_dir, "logs")
        os.makedirs(logs_dir, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        config_id = self.log["metadata"]["config_id"]
        filename = f"debate_log_{config_id}_{timestamp}.json"
        filepath = os.path.join(logs_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.log, f, indent=2, ensure_ascii=False)

        print(f"📊 Debate log saved to: {filepath}")

        return filepath

    ###############################################################
    # ACCESSORS
    ###############################################################

    def get_log(self):
        """Return the raw log dict for immediate metric computation."""
        return self.log

    def get_speeches(self):
        """Return all speech events."""
        return self.log["speeches"]

    def get_moderation_events(self):
        """Return all moderation events."""
        return self.log["moderation_events"]
