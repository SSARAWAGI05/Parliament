"""
Helpers for standardized final-output extraction and metadata.
"""


def extract_final_output_record(debate_log, config_id=None):
    """
    Return the standardized final output record for a debate log.

    Output types:
        - zero_shot_speech
        - judge_golden_speech
        - fallback_transcript_synthesis
        - missing
    """

    config_id = config_id or debate_log.get("metadata", {}).get("config_id", "unknown")

    existing = debate_log.get("final_output")
    if existing and existing.get("text"):
        return {
            "text": existing.get("text", ""),
            "type": existing.get("type", "missing"),
            "word_count": existing.get("word_count", 0),
            "evidence_context": existing.get("evidence_context", ""),
        }

    if config_id == "zero_shot":
        speeches = debate_log.get("speeches", [])
        if speeches:
            text = speeches[0].get("text", "")
            return _record(
                text,
                "zero_shot_speech",
                debate_log.get("baseline_evidence", "")
            )
        return _record("", "missing")

    judge = debate_log.get("judge") or {}
    golden = (judge.get("golden_speech") or "").strip()
    if len(golden) > 100:
        return _record(
            golden,
            "judge_golden_speech",
            judge.get("synthesis_evidence", "")
        )

    speeches = debate_log.get("speeches", [])
    if speeches:
        text = "\n\n".join(s.get("text", "") for s in speeches if s.get("text"))
        return _record(
            text,
            "fallback_transcript_synthesis",
            judge.get("synthesis_evidence", "")
        )

    return _record("", "missing")


def attach_final_output(debate_log, config_id=None):
    """
    Mutate the log dict in-memory to include standardized final output fields.
    """

    debate_log["final_output"] = extract_final_output_record(debate_log, config_id=config_id)
    return debate_log["final_output"]


def _record(text, output_type, evidence_context=""):
    text = text or ""
    return {
        "text": text,
        "type": output_type,
        "word_count": len(text.split()) if text else 0,
        "evidence_context": evidence_context or "",
    }
