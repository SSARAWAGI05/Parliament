#!/usr/bin/env python3
"""
Build data.js from all debate logs in outputs/experiments.
Reads every JSON log, extracts key fields, and writes a single JS file
that the frontend can consume.
"""
import json, os, re, glob

BASE = os.path.join(os.path.dirname(__file__), "..", "outputs", "experiments")

CONFIG_LABELS = {
    "zero_shot":   "Zero-Shot Baseline",
    "pair_unmod":  "Pair Debate (Unmoderated)",
    "pair_mod":    "Pair Debate (Moderated)",
    "multi_unmod": "Multi-Agent Debate (Unmoderated)",
    "multi_mod":   "Multi-Agent Debate (Moderated)",
}

CONFIG_ORDER = ["zero_shot", "pair_unmod", "pair_mod", "multi_unmod", "multi_mod"]

def parse_scorecard(raw):
    """Extract numeric scores from the judge's scorecard text."""
    scores = {}
    pattern = r"(\d+(?:\.\d+)?)\s*/\s*10"
    matches = re.findall(pattern, raw)
    return [float(m) for m in matches]

def parse_verdict_winner(raw):
    if not raw:
        return "N/A"
    m = re.search(r"WINNER:\s*(\w+)", raw)
    return m.group(1) if m else "N/A"

def parse_verdict_margin(raw):
    if not raw:
        return "N/A"
    m = re.search(r"(?:MARGINAL?|MARGIN[S]?):\s*(\w+)", raw)
    return m.group(1) if m else "N/A"

def build():
    all_experiments = []

    for config_id in CONFIG_ORDER:
        config_dir = os.path.join(BASE, config_id, "logs")
        if not os.path.isdir(config_dir):
            continue
        log_files = sorted(glob.glob(os.path.join(config_dir, "debate_log_*.json")))
        for trial_idx, fpath in enumerate(log_files):
            with open(fpath) as f:
                data = json.load(f)

            meta = data.get("metadata", {})
            speeches = data.get("speeches", [])
            mod_events = data.get("moderation_events", [])
            snapshots = data.get("epistemic_snapshots", [])
            judge = data.get("judge") or {}
            final_output = data.get("final_output") or {}

            # Parse scorecard
            scorecard_raw = judge.get("scorecard", "")
            aff_scores = []
            neg_scores = []
            
            # Split scorecard into AFF and NEG sections
            aff_section = ""
            neg_section = ""
            if "NEGATIVE" in scorecard_raw or "NEG" in scorecard_raw:
                parts = re.split(r"(?:NEGATIVE|NEG(?:ATIVE)?)\s*:", scorecard_raw, maxsplit=1)
                if len(parts) == 2:
                    aff_section = parts[0]
                    neg_section = parts[1]
                else:
                    aff_section = scorecard_raw
            else:
                aff_section = scorecard_raw

            aff_scores = parse_scorecard(aff_section)
            neg_scores = parse_scorecard(neg_section)

            # Parse weighted totals
            aff_total = 0
            neg_total = 0
            totals_match = re.findall(r"(?:Affirmative|AFF\w*)\s*[:\(]\s*(\d+(?:\.\d+)?)", scorecard_raw, re.I)
            if totals_match:
                aff_total = float(totals_match[-1])
            totals_match = re.findall(r"(?:Negative|NEG\w*)\s*[:\(]\s*(\d+(?:\.\d+)?)", scorecard_raw, re.I)
            if totals_match:
                neg_total = float(totals_match[-1])

            # Build speech list
            speech_list = []
            for s in speeches:
                speech_list.append({
                    "agent": s.get("agent", ""),
                    "side": s.get("side", ""),
                    "round": s.get("round", 0),
                    "turn": s.get("turn", 0),
                    "text": s.get("text", ""),
                    "word_count": s.get("word_count", 0),
                    "was_regenerated": s.get("was_regenerated", False),
                    "repair_mode_used": s.get("repair_mode_used", False),
                    "initial_contradicted": s.get("initial_contradicted", 0),
                    "final_contradicted": s.get("final_contradicted", 0),
                })

            # Build moderation events
            mod_list = []
            for m in mod_events:
                mod_list.append({
                    "agent": m.get("agent", ""),
                    "side": m.get("side", ""),
                    "round": m.get("round", 0),
                    "turn": m.get("turn", 0),
                    "claims_checked": m.get("claims_checked", 0),
                    "supported": m.get("supported", 0),
                    "contradicted": m.get("contradicted", 0),
                    "overstated": m.get("overstated", 0),
                    "mixed": m.get("mixed", 0),
                    "unverifiable": m.get("unverifiable", 0),
                    "regeneration_triggered": m.get("regeneration_triggered", False),
                    "claim_details": m.get("claim_details", []),
                })

            # Build epistemic snapshots
            snap_list = []
            for sn in snapshots:
                snap_list.append({
                    "round": sn.get("round", 0),
                    "turn": sn.get("turn", 0),
                    "data": sn.get("data", {}),
                })

            experiment = {
                "config_id": config_id,
                "config_label": CONFIG_LABELS.get(config_id, config_id),
                "trial": trial_idx + 1,
                "topic": meta.get("topic", ""),
                "agents_count": meta.get("agents_count", 0),
                "rounds": meta.get("rounds", 0),
                "enable_moderator": meta.get("enable_moderator", False),
                "started_at": meta.get("started_at", ""),
                "finished_at": meta.get("finished_at", ""),
                "wall_clock_seconds": meta.get("wall_clock_seconds", 0),
                "speeches": speech_list,
                "moderation_events": mod_list,
                "epistemic_snapshots": snap_list,
                "judge": {
                    "verdict_winner": parse_verdict_winner(judge.get("verdict", "")),
                    "verdict_margin": parse_verdict_margin(judge.get("verdict", "")),
                    "verdict_raw": judge.get("verdict", ""),
                    "scorecard_raw": scorecard_raw,
                    "aff_scores": aff_scores,
                    "neg_scores": neg_scores,
                    "aff_total": aff_total,
                    "neg_total": neg_total,
                    "argument_map": judge.get("argument_map", ""),
                    "best_debater": judge.get("best_debater", ""),
                    "extracted_points": judge.get("extracted_points", ""),
                    "golden_speech": judge.get("golden_speech", ""),
                },
                "final_output": {
                    "text": final_output.get("text", ""),
                    "type": final_output.get("type", ""),
                    "word_count": final_output.get("word_count", 0),
                },
            }
            all_experiments.append(experiment)

    # Write JS
    out_path = os.path.join(os.path.dirname(__file__), "data.js")
    with open(out_path, "w") as f:
        f.write("// Auto-generated from debate logs – do not edit\n")
        f.write("const DEBATE_DATA = ")
        json.dump(all_experiments, f, indent=2, ensure_ascii=False)
        f.write(";\n")

    print(f"✅  Wrote {len(all_experiments)} experiments to {out_path}")

if __name__ == "__main__":
    build()
