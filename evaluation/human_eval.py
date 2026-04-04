"""
Human Evaluation Support Module

Provides tools for generating blinded evaluation datasets,
annotation schemas, inter-annotator agreement computation,
and integration of human scores with automated metrics.
"""

import os
import csv
import json
import random
import string
from datetime import datetime


###############################################################
# BLINDED EXPORT
###############################################################

def export_blinded_dataset(debate_logs, output_dir):
    """
    Export speeches from multiple debate logs into a blinded CSV
    suitable for human evaluation.

    Strips agent names, system labels, and configuration info.
    Assigns random anonymized IDs.

    Args:
        debate_logs: List of debate log dicts (from DebateLogger)
        output_dir:  Directory to save the blinded CSV

    Returns:
        Tuple (csv_path, key_path) — the blinded dataset and the de-anonymization key
    """

    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = os.path.join(output_dir, f"blinded_speeches_{timestamp}.csv")
    key_path = os.path.join(output_dir, f"deblinding_key_{timestamp}.json")

    rows = []
    key_map = {}

    for log in debate_logs:

        config_id = log.get("metadata", {}).get("config_id", "unknown")
        topic = log.get("metadata", {}).get("topic", "unknown")

        for speech in log.get("speeches", []):

            anon_id = _generate_anon_id()

            rows.append({
                "anon_id": anon_id,
                "topic": topic,
                "speech_text": speech.get("text", ""),
                "word_count": speech.get("word_count", 0),
            })

            key_map[anon_id] = {
                "config_id": config_id,
                "agent": speech.get("agent", ""),
                "side": speech.get("side", ""),
                "round": speech.get("round", 0),
                "turn": speech.get("turn", 0),
                "topic": topic,
            }

    # Shuffle to eliminate ordering bias
    random.shuffle(rows)

    # Write blinded CSV
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["anon_id", "topic", "speech_text", "word_count"])
        writer.writeheader()
        writer.writerows(rows)

    # Write de-anonymization key
    with open(key_path, "w", encoding="utf-8") as f:
        json.dump(key_map, f, indent=2, ensure_ascii=False)

    print(f"📋 Blinded dataset: {csv_path}")
    print(f"🔑 De-blinding key: {key_path}")

    return csv_path, key_path


###############################################################
# ANNOTATION SCHEMA
###############################################################

def generate_annotation_template(output_dir, anon_ids=None):
    """
    Generate a CSV annotation template for human evaluators.

    Columns:
        anon_id, coherence (1-10), persuasiveness (1-10),
        factual_accuracy (1-10), evidence_quality (1-10),
        overall_quality (1-10), notes

    Args:
        output_dir: Directory to save the template
        anon_ids:   Optional list of anonymized IDs to include

    Returns:
        Path to the annotation template CSV
    """

    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(output_dir, f"annotation_template_{timestamp}.csv")

    fieldnames = [
        "anon_id",
        "evaluator_id",
        "coherence",
        "persuasiveness",
        "factual_accuracy",
        "evidence_quality",
        "overall_quality",
        "notes",
    ]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        if anon_ids:
            for aid in anon_ids:
                writer.writerow({
                    "anon_id": aid,
                    "evaluator_id": "",
                    "coherence": "",
                    "persuasiveness": "",
                    "factual_accuracy": "",
                    "evidence_quality": "",
                    "overall_quality": "",
                    "notes": "",
                })

    print(f"📝 Annotation template: {path}")

    return path


###############################################################
# INTER-ANNOTATOR AGREEMENT
###############################################################

def compute_agreement(annotations_list, metric_key="overall_quality"):
    """
    Compute inter-annotator agreement (Krippendorff's alpha approximation).

    Args:
        annotations_list: List of dicts, each with 'anon_id', 'evaluator_id',
                          and the metric_key column
        metric_key:       Which rating column to compute agreement on

    Returns:
        Dict with agreement statistics
    """

    # Group by anon_id
    by_item = {}
    for ann in annotations_list:
        aid = ann.get("anon_id")
        score = ann.get(metric_key)

        if aid is None or score is None or score == "":
            continue

        try:
            score = float(score)
        except (ValueError, TypeError):
            continue

        if aid not in by_item:
            by_item[aid] = []
        by_item[aid].append(score)

    # Filter items with at least 2 ratings
    multi_rated = {k: v for k, v in by_item.items() if len(v) >= 2}

    if not multi_rated:
        return {"agreement": None, "note": "Not enough multi-rated items"}

    # Pairwise agreement (proportion within 1 point)
    agreements = 0
    total_pairs = 0

    for scores in multi_rated.values():
        for i in range(len(scores)):
            for j in range(i + 1, len(scores)):
                total_pairs += 1
                if abs(scores[i] - scores[j]) <= 1:
                    agreements += 1

    pairwise_agreement = agreements / total_pairs if total_pairs > 0 else 0

    # Mean absolute deviation between annotators
    deviations = []
    for scores in multi_rated.values():
        for i in range(len(scores)):
            for j in range(i + 1, len(scores)):
                deviations.append(abs(scores[i] - scores[j]))

    mean_deviation = sum(deviations) / len(deviations) if deviations else 0

    return {
        "items_rated": len(multi_rated),
        "total_pairs": total_pairs,
        "pairwise_agreement_within_1": round(pairwise_agreement, 4),
        "mean_absolute_deviation": round(mean_deviation, 4),
    }


###############################################################
# MERGE HUMAN + AUTOMATED SCORES
###############################################################

def merge_scores(automated_summaries, human_annotations, deblinding_key):
    """
    Merge human evaluation scores with automated metrics.

    Args:
        automated_summaries: Dict mapping config_id → comparison summary dict
        human_annotations:   List of annotation dicts (with anon_id, scores)
        deblinding_key:      Dict mapping anon_id → {config_id, agent, ...}

    Returns:
        List of merged dicts with both human and automated scores
    """

    merged = []

    for ann in human_annotations:
        anon_id = ann.get("anon_id")

        if anon_id not in deblinding_key:
            continue

        identity = deblinding_key[anon_id]
        config_id = identity.get("config_id", "unknown")

        entry = {
            "anon_id": anon_id,
            "config_id": config_id,
            "agent": identity.get("agent"),
            "side": identity.get("side"),
            "round": identity.get("round"),
            "human_coherence": ann.get("coherence"),
            "human_persuasiveness": ann.get("persuasiveness"),
            "human_factual_accuracy": ann.get("factual_accuracy"),
            "human_evidence_quality": ann.get("evidence_quality"),
            "human_overall": ann.get("overall_quality"),
        }

        # Attach automated metrics for this config
        if config_id in automated_summaries:
            auto = automated_summaries[config_id]
            entry["auto_factual_accuracy"] = auto.get("factual_accuracy")
            entry["auto_hallucination_rate"] = auto.get("hallucination_rate")
            entry["auto_citation_density"] = auto.get("citation_density")

        merged.append(entry)

    return merged


###############################################################
# UTILITY
###############################################################

def _generate_anon_id(length=8):
    """Generate a random anonymized ID."""
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=length))
