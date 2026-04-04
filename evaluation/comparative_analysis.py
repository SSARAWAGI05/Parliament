"""
Comparative analysis centered directly on hypothesis testing.
"""

import os
import sys
import json
import glob
import argparse
from collections import defaultdict, Counter
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from evaluation.metrics import compute_comparison_summary
from evaluation.final_output import attach_final_output, extract_final_output_record


OUTPUT_BASE = "/Volumes/SARAWAGI/Projects/SingleAgentDebate/Modular_Copy/outputs/experiments"
MODEL_CONFIGS = ["zero_shot", "pair_unmod", "pair_mod", "multi_unmod", "multi_mod"]
MODEL_NAMES = {
    "zero_shot": "Zero-Shot (Baseline)",
    "pair_unmod": "Pair Unmoderated",
    "pair_mod": "Pair Moderated",
    "multi_unmod": "Multi-Agent Unmoderated",
    "multi_mod": "Multi-Agent Moderated (Full)",
}
H1_PAIRS = [
    ("zero_shot", "pair_unmod"),
    ("zero_shot", "pair_mod"),
    ("zero_shot", "multi_unmod"),
    ("zero_shot", "multi_mod"),
]
H2_PAIRS = [
    ("pair_unmod", "pair_mod"),
    ("multi_unmod", "multi_mod"),
]


def load_all_logs(output_base=OUTPUT_BASE):
    all_logs = {}

    for config in MODEL_CONFIGS:
        log_dir = os.path.join(output_base, config, "logs")
        if not os.path.isdir(log_dir):
            continue

        per_topic = defaultdict(list)
        for filepath in sorted(glob.glob(os.path.join(log_dir, "*.json"))):
            if os.path.basename(filepath).startswith("._"):
                continue
            try:
                with open(filepath, "r", encoding="utf-8") as handle:
                    log = json.load(handle)
                attach_final_output(log, config_id=config)
                log["_filepath"] = filepath
                topic = log.get("metadata", {}).get("topic", "unknown")
                per_topic[topic].append(log)
            except Exception as exc:
                print(f"  ⚠ Failed to load {filepath}: {exc}")

        all_logs[config] = {}
        for topic, logs in per_topic.items():
            logs.sort(key=_log_sort_key)
            for idx, log in enumerate(logs, start=1):
                log["_trial_index"] = idx
            all_logs[config][topic] = logs

    return all_logs


def compute_metrics_overview(all_logs):
    per_debate = []
    model_averages = {}

    for config in MODEL_CONFIGS:
        for topic, logs in all_logs.get(config, {}).items():
            for log in logs:
                summary = compute_comparison_summary(log)
                summary["trial"] = log.get("_trial_index")
                summary["config_display"] = MODEL_NAMES.get(config, config)
                summary["final_output_type"] = log.get("final_output", {}).get("type", "missing")
                per_debate.append(summary)

    grouped = defaultdict(list)
    for row in per_debate:
        grouped[row["config_id"]].append(row)

    for config, rows in grouped.items():
        numeric_keys = [
            "wall_clock_seconds",
            "citation_density",
            "evidence_grounding_ratio",
            "rebuttal_rate",
            "regeneration_count",
            "regeneration_rate",
            "contradiction_reduction_after_regen",
            "final_supported_rate",
            "final_contradiction_rate",
            "final_unverifiable_rate",
            "final_claim_density",
        ]
        model_averages[config] = {
            "config_id": config,
            "config_display": MODEL_NAMES.get(config, config),
            "runs": len(rows),
        }
        for key in numeric_keys:
            model_averages[config][key] = _mean([row.get(key, 0) for row in rows])

    return {
        "per_debate": per_debate,
        "model_averages": [model_averages[cfg] for cfg in MODEL_CONFIGS if cfg in model_averages],
    }


def run_factcheck_analysis(all_logs):
    from evaluation.posthoc_factcheck import factcheck_output

    print("\n" + "=" * 70)
    print("  POST-HOC FACT-CHECK: STANDARDIZED FINAL OUTPUTS")
    print("=" * 70)

    results = defaultdict(lambda: defaultdict(list))

    for config in MODEL_CONFIGS:
        for topic, logs in all_logs.get(config, {}).items():
            for log in logs:
                final_output = extract_final_output_record(log, config_id=config)
                if not final_output.get("text"):
                    continue
                print(f"  Checking {config} | trial {log.get('_trial_index')} | {topic[:50]}")
                result = factcheck_output(
                    final_output["text"],
                    evidence_context=final_output.get("evidence_context", "")
                )
                result["trial"] = log.get("_trial_index")
                result["final_output_type"] = final_output["type"]
                log["posthoc_factcheck"] = result
                filepath = log.get("_filepath")
                if filepath:
                    persisted = {k: v for k, v in log.items() if not k.startswith("_")}
                    with open(filepath, "w", encoding="utf-8") as handle:
                        json.dump(persisted, handle, indent=2, ensure_ascii=False, default=str)
                results[config][topic].append(result)

    return {
        config: {topic: entries for topic, entries in topics.items()}
        for config, topics in results.items()
    }


def run_cross_eval_analysis(all_logs):
    from evaluation.cross_eval import blind_compare

    print("\n" + "=" * 70)
    print("  BLIND CROSS-EVALUATION: SAME TOPIC, SAME TRIAL")
    print("=" * 70)

    results = {"h1": [], "h2": []}

    for hypothesis, pairs in [("h1", H1_PAIRS), ("h2", H2_PAIRS)]:
        for model_a, model_b in pairs:
            for topic, paired_logs in _paired_logs(all_logs, model_a, model_b).items():
                for trial, log_a, log_b in paired_logs:
                    output_a = extract_final_output_record(log_a, config_id=model_a)["text"]
                    output_b = extract_final_output_record(log_b, config_id=model_b)["text"]
                    if not output_a or not output_b:
                        continue

                    result = blind_compare(
                        output_a,
                        output_b,
                        topic,
                        label_a=model_a,
                        label_b=model_b,
                        trial=trial,
                        pair=f"{model_a} vs {model_b}",
                    )
                    results[hypothesis].append(result)
                    print(
                        f"  {model_a} vs {model_b} | trial {trial} | {topic[:40]} "
                        f"→ {result['actual_winner']} ({result['margin']})"
                    )

    return results


def build_hypothesis_report(all_logs, pairs, cross_eval_results=None):
    report = []

    for model_a, model_b in pairs:
        topics = _paired_logs(all_logs, model_a, model_b)
        pair_report = {
            "pair": f"{model_a} vs {model_b}",
            "label_a": MODEL_NAMES.get(model_a, model_a),
            "label_b": MODEL_NAMES.get(model_b, model_b),
            "topic_results": [],
        }

        all_a_process = []
        all_b_process = []
        all_a_final = []
        all_b_final = []

        for topic, paired_logs in sorted(topics.items()):
            topic_entry = {
                "topic": topic,
                "trials_compared": len(paired_logs),
            }

            metrics_a = []
            metrics_b = []
            fact_a = []
            fact_b = []

            for trial, log_a, log_b in paired_logs:
                metrics_a.append(compute_comparison_summary(log_a))
                metrics_b.append(compute_comparison_summary(log_b))
                fact_a.append(log_a.get("posthoc_factcheck", {}))
                fact_b.append(log_b.get("posthoc_factcheck", {}))

            avg_a_process = _average_metric_dicts(metrics_a, [
                "citation_density",
                "evidence_grounding_ratio",
                "rebuttal_rate",
                "regeneration_rate",
                "contradiction_reduction_after_regen",
                "wall_clock_seconds",
            ])
            avg_b_process = _average_metric_dicts(metrics_b, [
                "citation_density",
                "evidence_grounding_ratio",
                "rebuttal_rate",
                "regeneration_rate",
                "contradiction_reduction_after_regen",
                "wall_clock_seconds",
            ])

            avg_a_final = _average_factcheck_dicts(fact_a)
            avg_b_final = _average_factcheck_dicts(fact_b)

            topic_entry["average_process_metrics"] = {
                model_a: avg_a_process,
                model_b: avg_b_process,
            }
            topic_entry["average_factual_metrics"] = {
                model_a: avg_a_final,
                model_b: avg_b_final,
            }
            pair_report["topic_results"].append(topic_entry)
            all_a_process.append(avg_a_process)
            all_b_process.append(avg_b_process)
            all_a_final.append(avg_a_final)
            all_b_final.append(avg_b_final)

        pair_cross_eval = [
            result for result in (cross_eval_results or [])
            if result.get("pair") == f"{model_a} vs {model_b}"
        ]
        pair_report["average_process_metrics"] = {
            model_a: _average_metric_dicts(all_a_process, _process_keys()),
            model_b: _average_metric_dicts(all_b_process, _process_keys()),
        }
        pair_report["average_factual_metrics"] = {
            model_a: _average_factcheck_dicts(all_a_final),
            model_b: _average_factcheck_dicts(all_b_final),
        }
        pair_report["overall_mean_deltas"] = _compute_mean_deltas(
            pair_report["average_process_metrics"][model_a],
            pair_report["average_process_metrics"][model_b],
            pair_report["average_factual_metrics"][model_a],
            pair_report["average_factual_metrics"][model_b],
        )
        pair_report["blind_comparison"] = summarize_cross_eval_pair(pair_cross_eval, model_a, model_b)
        report.append(pair_report)

    return report


def summarize_cross_eval_pair(results, model_a, model_b):
    if not results:
        return {
            "total_runs": 0,
            "win_counts": {},
            "per_topic_win_counts": {},
            "mean_score_delta": 0.0,
            "margin_distribution": {},
        }

    win_counts = Counter(result.get("actual_winner", "TIE") for result in results)
    per_topic = defaultdict(Counter)
    margins = Counter(result.get("margin", "UNKNOWN") for result in results)
    score_deltas = []

    for result in results:
        per_topic[result.get("topic", "unknown")][result.get("actual_winner", "TIE")] += 1
        label_map = result.get("label_map", {})
        score_a = result.get("weighted_a", 0)
        score_b = result.get("weighted_b", 0)
        mapped_a = label_map.get("SPEECH_A")
        mapped_b = label_map.get("SPEECH_B")
        if mapped_a == model_a and mapped_b == model_b:
            score_deltas.append(round(score_b - score_a, 4))
        elif mapped_a == model_b and mapped_b == model_a:
            score_deltas.append(round(score_a - score_b, 4))

    return {
        "total_runs": len(results),
        "win_counts": dict(win_counts),
        "per_topic_win_counts": {topic: dict(counter) for topic, counter in per_topic.items()},
        "mean_score_delta": _mean(score_deltas),
        "margin_distribution": dict(margins),
    }


def save_results(artifact, output_base=OUTPUT_BASE):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(output_base, f"comparative_analysis_{timestamp}.json")
    with open(filepath, "w", encoding="utf-8") as handle:
        json.dump(artifact, handle, indent=2, ensure_ascii=False, default=str)
    print(f"\n📊 Results saved to: {filepath}")
    return filepath


def run_full_analysis(output_base=OUTPUT_BASE, mode="metrics_only"):
    print("\n" + "═" * 70)
    print("  HYPOTHESIS-DRIVEN COMPARATIVE ANALYSIS")
    print("═" * 70)

    all_logs = load_all_logs(output_base)
    metrics_overview = compute_metrics_overview(all_logs)

    factcheck_results = {}
    if mode in {"with_factcheck", "full"}:
        factcheck_results = run_factcheck_analysis(all_logs)
        metrics_overview = compute_metrics_overview(all_logs)

    cross_eval_results = {"h1": [], "h2": []}
    if mode == "full":
        cross_eval_results = run_cross_eval_analysis(all_logs)

    artifact = {
        "timestamp": datetime.now().isoformat(),
        "metrics_overview": metrics_overview,
        "posthoc_factcheck": factcheck_results,
        "blind_cross_eval": cross_eval_results,
        "hypothesis_h1": build_hypothesis_report(
            all_logs,
            H1_PAIRS,
            cross_eval_results.get("h1", []),
        ),
        "hypothesis_h2": build_hypothesis_report(
            all_logs,
            H2_PAIRS,
            cross_eval_results.get("h2", []),
        ),
    }

    _print_hypothesis_summary("H1", artifact["hypothesis_h1"])
    _print_hypothesis_summary("H2", artifact["hypothesis_h2"])
    save_results(artifact, output_base)
    return artifact


def _print_hypothesis_summary(label, reports):
    print("\n" + "=" * 70)
    print(f"  {label} SUMMARY")
    print("=" * 70)
    for item in reports:
        pair = item["pair"]
        factual = item["overall_mean_deltas"]["factual"]
        process = item["overall_mean_deltas"]["process"]
        blind = item["blind_comparison"]
        print(f"  {pair}")
        print(
            f"    Final factual delta (supported / contradiction): "
            f"{factual.get('supported_rate_delta', 0):.3f} / "
            f"{factual.get('contradiction_rate_delta', 0):.3f}"
        )
        print(
            f"    Process delta (citations / grounding / runtime): "
            f"{process.get('citation_density_delta', 0):.3f} / "
            f"{process.get('evidence_grounding_ratio_delta', 0):.3f} / "
            f"{process.get('wall_clock_seconds_delta', 0):.3f}"
        )
        if blind.get("total_runs", 0):
            print(
                f"    Blind wins: {blind.get('win_counts', {})} | "
                f"mean score delta: {blind.get('mean_score_delta', 0):.3f}"
            )
        else:
            print("    Blind wins: not run in this mode")


def _paired_logs(all_logs, model_a, model_b):
    topics = {}
    shared_topics = set(all_logs.get(model_a, {}).keys()) & set(all_logs.get(model_b, {}).keys())
    for topic in shared_topics:
        logs_a = {log.get("_trial_index"): log for log in all_logs[model_a][topic]}
        logs_b = {log.get("_trial_index"): log for log in all_logs[model_b][topic]}
        shared_trials = sorted(set(logs_a) & set(logs_b))
        topics[topic] = [(trial, logs_a[trial], logs_b[trial]) for trial in shared_trials]
    return topics


def _average_metric_dicts(dicts, keys):
    if not dicts:
        return {key: 0.0 for key in keys}
    return {key: _mean([item.get(key, 0) for item in dicts]) for key in keys}


def _average_factcheck_dicts(dicts):
    keys = [
        "supported_rate",
        "contradiction_rate",
        "overstated_rate",
        "unverifiable_rate",
        "claim_density_per_100w",
        "factual_accuracy",
    ]
    if not dicts:
        return {key: 0.0 for key in keys}
    return {key: _mean([item.get(key, 0) for item in dicts]) for key in keys}


def _compute_mean_deltas(process_a, process_b, fact_a, fact_b):
    process_deltas = {
        f"{key}_delta": round(process_b.get(key, 0) - process_a.get(key, 0), 4)
        for key in _process_keys()
    }
    fact_deltas = {
        "supported_rate_delta": round(fact_b.get("supported_rate", 0) - fact_a.get("supported_rate", 0), 4),
        "contradiction_rate_delta": round(fact_b.get("contradiction_rate", 0) - fact_a.get("contradiction_rate", 0), 4),
        "overstated_rate_delta": round(fact_b.get("overstated_rate", 0) - fact_a.get("overstated_rate", 0), 4),
        "unverifiable_rate_delta": round(fact_b.get("unverifiable_rate", 0) - fact_a.get("unverifiable_rate", 0), 4),
        "claim_density_delta": round(fact_b.get("claim_density_per_100w", 0) - fact_a.get("claim_density_per_100w", 0), 4),
        "factual_accuracy_delta": round(fact_b.get("factual_accuracy", 0) - fact_a.get("factual_accuracy", 0), 4),
    }
    return {
        "process": process_deltas,
        "factual": fact_deltas,
    }


def _process_keys():
    return [
        "citation_density",
        "evidence_grounding_ratio",
        "rebuttal_rate",
        "regeneration_rate",
        "contradiction_reduction_after_regen",
        "wall_clock_seconds",
    ]


def _mean(values):
    cleaned = [value for value in values if isinstance(value, (int, float))]
    if not cleaned:
        return 0.0
    return round(sum(cleaned) / len(cleaned), 4)


def _log_sort_key(log):
    return (
        log.get("metadata", {}).get("started_at", ""),
        log.get("_filepath", ""),
    )


def main():
    parser = argparse.ArgumentParser(
        description="Run comparative analysis across debate model architectures"
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="metrics_only",
        choices=["metrics_only", "with_factcheck", "full"],
        help="metrics_only: process metrics only | with_factcheck: add standardized fact-checking | full: add fact-checking and blind cross-eval",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=OUTPUT_BASE,
        help="Output directory with experiment results",
    )
    args = parser.parse_args()
    run_full_analysis(output_base=args.output, mode=args.mode)


if __name__ == "__main__":
    main()
