"""
Experiment Runner — Controlled Hypothesis Testing Pipeline

Runs debate experiments topic-by-topic with multiple trials
for reproducibility. Designed for intermittent endpoint
availability — tracks progress and resumes automatically.

Configurations (5 system variants):

    zero_shot       — 1 LLM call, no debate (baseline)
    pair_unmod      — 2 agents, moderator OFF
    pair_mod        — 2 agents, moderator ON
    multi_unmod     — 4 agents, moderator OFF
    multi_mod       — 4 agents, moderator ON

Execution order (per topic):
    trial 1: zero_shot → pair_unmod → pair_mod → multi_unmod → multi_mod
    trial 2: zero_shot → pair_unmod → pair_mod → multi_unmod → multi_mod

Usage:
    python3 evaluation/experiment.py --dry-run
    python3 evaluation/experiment.py --topic-index 0
    python3 evaluation/experiment.py --all
"""

import os
import sys
import json
import time
import argparse
import requests
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


###############################################################
# CONFIGURATION
###############################################################

OUTPUT_BASE = "/Volumes/SARAWAGI/Projects/SingleAgentDebate/Modular_Copy/outputs/experiments"
PROGRESS_FILE = os.path.join(OUTPUT_BASE, "progress.json")

TRIALS_PER_TOPIC = 2

# Fixed configs in execution order
CONFIGS = {
    "zero_shot": {
        "agents_count": 0,
        "enable_moderator": False,
        "description": "Single-Agent Retrieval Baseline",
    },
    "pair_unmod": {
        "agents_count": 2,
        "enable_moderator": False,
        "description": "Pair Unmoderated (1v1)",
    },
    "pair_mod": {
        "agents_count": 2,
        "enable_moderator": True,
        "description": "Pair Moderated (1v1)",
    },
    "multi_unmod": {
        "agents_count": 4,
        "enable_moderator": False,
        "description": "Multi-Agent Unmoderated",
    },
    "multi_mod": {
        "agents_count": 4,
        "enable_moderator": True,
        "description": "Multi-Agent Moderated (Full)",
    },
}

CONFIG_ORDER = ["zero_shot", "pair_unmod", "pair_mod", "multi_unmod", "multi_mod"]

# Fixed 5 topics — one per category, balanced complexity/risk
# These are deterministic for reproducibility
EXPERIMENT_TOPICS = [
    "Universal Basic Income should be implemented globally",                      # Policy, C2, R2
    "Social media does more harm than good to society",                          # Technology, C1, R2
    "Nuclear energy is the best solution to climate change",                     # Science, C2, R3
    "Cultural appropriation is harmful and should be discouraged",               # Social, C2, R1
    "The right to privacy outweighs national security concerns",                # Ethics, C2, R1
]


###############################################################
# PROGRESS TRACKING
###############################################################

def load_progress():
    """Load progress from disk. Returns set of completed run keys."""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            data = json.load(f)
        return set(data.get("completed", []))
    return set()


def save_progress(completed):
    """Save progress to disk."""
    os.makedirs(os.path.dirname(PROGRESS_FILE), exist_ok=True)
    with open(PROGRESS_FILE, "w") as f:
        json.dump({
            "completed": list(completed),
            "last_updated": datetime.now().isoformat(),
        }, f, indent=2)


def run_key(topic_idx, config_id, trial):
    """Generate a unique key for a specific run."""
    return f"topic{topic_idx}_{config_id}_trial{trial}"


###############################################################
# ENDPOINT HEALTH CHECK
###############################################################

def check_endpoints():
    """Test if LLM endpoints are reachable."""
    from config.settings import MODEL_URLS

    print("\n🔌 Checking endpoint connectivity...")
    all_ok = True

    for url in MODEL_URLS:
        try:
            r = requests.post(url, json={"prompt": "test", "temperature": 0.1}, timeout=150)
            if r.status_code == 200:
                print(f"  ✅ {url}")
            else:
                print(f"  ⚠  {url} — status {r.status_code}")
                all_ok = False
        except Exception as e:
            print(f"  ❌ {url} — {e}")
            all_ok = False

    return all_ok


###############################################################
# RUN SINGLE EXPERIMENT
###############################################################

def run_single(topic, config_id, trial, output_base):
    """
    Run a single experiment (one topic × one config × one trial).
    Returns True on success, False on failure.
    """
    config = CONFIGS[config_id]
    output_dir = os.path.join(output_base, config_id)
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  {config['description']} — Trial {trial}")
    print(f"  Topic: {topic[:60]}...")
    print(f"{'='*60}\n")

    try:
        if config_id == "zero_shot":
            _run_zero_shot(topic, config_id, output_dir)
        else:
            _run_debate(topic, config_id, config, output_dir)
        return True

    except Exception as e:
        print(f"\n❌ FAILED: {config_id} trial {trial} — {e}")
        return False


def _run_debate(topic, config_id, config, output_dir):
    """Run a debate-based experiment with logging."""
    from debate.orchestrator import run_debate_with_logging

    run_debate_with_logging(
        topic,
        config_id=config_id,
        agents_count=config["agents_count"],
        enable_moderator=config["enable_moderator"],
        output_dir=output_dir,
    )


def _run_zero_shot(topic, config_id, output_dir):
    """Run a single-agent baseline with the same retrieval tools."""
    from evaluation.logger import DebateLogger
    from core.router import router
    from llm.model_client import safe_generate
    from config.settings import DEFAULT_TEMPERATURE
    from debate.agents import DebateAgent, AFFIRMATIVE_PERSONAS

    logger = DebateLogger(topic, config_id, 0, 0, False)
    endpoint = router.next_endpoint()
    single_agent = DebateAgent(1, "AFFIRMATIVE", AFFIRMATIVE_PERSONAS[0])
    evidence = single_agent.gather_evidence(topic)

    prompt = f"""
You are an expert academic debater working as a SINGLE AGENT baseline.

You must write one comprehensive final speech taking a clear stance on:

{topic}

AVAILABLE EVIDENCE

{evidence}

Structure:
1. Introduction — state your position clearly
2. Supporting arguments — present 3-4 distinct evidence-backed arguments
3. Counterarguments — anticipate and dismantle opposition points
4. Conclusion — powerful closing statement

Rules:
- Use formal academic language
- Use the evidence block as the only factual source of truth
- Every factual claim must cite an evidence identifier from the evidence block
- Valid citation formats are [WEB-x], [WIKI-1], and [PAPER-x]
- If evidence is insufficient, use cautious logical reasoning instead of inventing facts
- Do not fabricate statistics, reports, studies, or quotes
- Be logically rigorous and persuasive
- Minimum 400 words
- Output ONLY the speech text, no meta-commentary
"""

    speech = safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=DEFAULT_TEMPERATURE,
        min_words=300,
        min_sentences=8
    )
    logger.log_speech("SINGLE_AGENT", "NEUTRAL", 1, 1, speech, endpoint=endpoint)
    logger.log_baseline_evidence(evidence)
    logger.log_final_output(config_id=config_id)
    logger.save(output_dir)


###############################################################
# RUN TOPIC BATCH
###############################################################

def run_topic(topic_idx, output_base=OUTPUT_BASE):
    """
    Run all configs × all trials for a single topic.
    Skips already-completed runs (resumable).
    Returns (completed_count, failed_count, skipped_count).
    """
    topic = EXPERIMENT_TOPICS[topic_idx]
    completed = load_progress()

    total = len(CONFIG_ORDER) * TRIALS_PER_TOPIC
    done = 0
    failed = 0
    skipped = 0

    print(f"\n{'═'*60}")
    print(f"  TOPIC {topic_idx + 1}/5: {topic}")
    print(f"  Runs needed: {total}")
    print(f"{'═'*60}")

    for trial in range(1, TRIALS_PER_TOPIC + 1):

        print(f"\n  ──── Trial {trial}/{TRIALS_PER_TOPIC} ────")

        for config_id in CONFIG_ORDER:

            key = run_key(topic_idx, config_id, trial)

            if key in completed:
                print(f"  ⏭  Skipping {config_id} trial {trial} (already done)")
                skipped += 1
                continue

            success = run_single(topic, config_id, trial, output_base)

            if success:
                completed.add(key)
                save_progress(completed)
                done += 1
                print(f"  ✅ {config_id} trial {trial} — DONE ({done + skipped}/{total})")
            else:
                failed += 1
                print(f"\n  ❌ {config_id} trial {trial} — FAILED")
                print(f"  Stopping topic {topic_idx + 1}. Restart when endpoints are back.\n")
                return done, failed, skipped

    return done, failed, skipped


###############################################################
# RUN ALL TOPICS
###############################################################

def run_all(output_base=OUTPUT_BASE):
    """
    Run all 5 topics sequentially. Stops on first failure.
    Resumes from where it left off on restart.
    """
    total_done = 0
    total_failed = 0
    total_skipped = 0

    for idx in range(len(EXPERIMENT_TOPICS)):
        done, failed, skipped = run_topic(idx, output_base)
        total_done += done
        total_failed += failed
        total_skipped += skipped

        if failed > 0:
            print(f"\n⚠  Stopped at topic {idx + 1} due to failure.")
            print(f"   Restart to resume from where we left off.")
            break

        print(f"\n✅ Topic {idx + 1}/5 complete!\n")

    _print_final_summary(total_done, total_failed, total_skipped)


def _print_final_summary(done, failed, skipped):
    """Print overall experiment progress."""
    total = len(EXPERIMENT_TOPICS) * len(CONFIG_ORDER) * TRIALS_PER_TOPIC

    completed = load_progress()

    print(f"\n{'═'*60}")
    print(f"  EXPERIMENT PROGRESS")
    print(f"{'═'*60}")
    print(f"  Total runs needed:  {total}")
    print(f"  Already completed:  {len(completed)}")
    print(f"  This session:       {done} new, {skipped} skipped, {failed} failed")
    print(f"  Remaining:          {total - len(completed)}")
    print(f"{'═'*60}")

    # Show per-topic status
    for idx, topic in enumerate(EXPERIMENT_TOPICS):
        topic_total = len(CONFIG_ORDER) * TRIALS_PER_TOPIC
        topic_done = sum(1 for c in CONFIG_ORDER for t in range(1, TRIALS_PER_TOPIC + 1)
                         if run_key(idx, c, t) in completed)

        status = "✅" if topic_done == topic_total else f"⏳ {topic_done}/{topic_total}"
        print(f"  [{idx}] {status}  {topic[:55]}")


###############################################################
# DRY RUN
###############################################################

def dry_run():
    """Print experiment plan without executing."""
    completed = load_progress()
    total = len(EXPERIMENT_TOPICS) * len(CONFIG_ORDER) * TRIALS_PER_TOPIC

    print(f"\n{'═'*60}")
    print(f"  EXPERIMENT PLAN (DRY RUN)")
    print(f"{'═'*60}")
    print(f"  Topics:          {len(EXPERIMENT_TOPICS)}")
    print(f"  Configs:         {len(CONFIG_ORDER)}")
    print(f"  Trials/topic:    {TRIALS_PER_TOPIC}")
    print(f"  Total runs:      {total}")
    print(f"  Already done:    {len(completed)}")
    print(f"  Remaining:       {total - len(completed)}")
    print(f"{'═'*60}\n")

    for idx, topic in enumerate(EXPERIMENT_TOPICS):
        print(f"  Topic {idx}: {topic}")

        for trial in range(1, TRIALS_PER_TOPIC + 1):
            for config_id in CONFIG_ORDER:
                key = run_key(idx, config_id, trial)
                status = "✅ DONE" if key in completed else "⬜ TODO"
                print(f"    {status}  {config_id} trial {trial}")

        print()


###############################################################
# CLI
###############################################################

def main():
    parser = argparse.ArgumentParser(
        description="Run controlled debate experiments for hypothesis testing"
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--topic-index", type=int, choices=[0, 1, 2, 3, 4],
        help="Run a specific topic by index (0-4)"
    )
    group.add_argument(
        "--all", action="store_true",
        help="Run all topics sequentially"
    )
    group.add_argument(
        "--dry-run", action="store_true",
        help="Print experiment plan without executing"
    )
    group.add_argument(
        "--status", action="store_true",
        help="Show current progress"
    )

    parser.add_argument(
        "--skip-health-check", action="store_true",
        help="Skip endpoint health check"
    )
    parser.add_argument(
        "--output", type=str, default=OUTPUT_BASE,
        help="Output base directory"
    )

    args = parser.parse_args()

    if args.dry_run:
        dry_run()
        return

    if args.status:
        _print_final_summary(0, 0, 0)
        return

    # Health check
    if not args.skip_health_check:
        if not check_endpoints():
            print("\n❌ Endpoints not reachable. Fix them and try again.")
            print("   Use --skip-health-check to bypass.\n")
            return

    if args.all:
        run_all(args.output)
    elif args.topic_index is not None:
        done, failed, skipped = run_topic(args.topic_index, args.output)
        _print_final_summary(done, failed, skipped)


if __name__ == "__main__":
    main()
