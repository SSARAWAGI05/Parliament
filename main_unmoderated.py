"""
Main entry point for the UNMODERATED Multi-Agent Debate System (Baseline)
Used for ablation studies to compare against the fully moderated system.
"""

import os
import sys
from datetime import datetime

from debate.orchestrator import run_debate

OUTPUT_DIR = "outputs/debates_unmoderated"


def ensure_output_dir():
    """
    Ensure output directory exists for unmoderated runs.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_debate(transcript):
    """
    Save debate transcript to file in the unmoderated directory.
    """
    ensure_output_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"debate_unmoderated_{timestamp}.txt"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(transcript)

    return filepath


def print_banner():
    """
    Print unmoderated system banner.
    """
    print("\n" + "=" * 60)
    print(" Multi-Agent Debate System (UNMODERATED BASELINE) ")
    print("=" * 60)
    print("This mode disables the Moderator. No fact-checking, no regens.")
    print("Type 'exit' to quit\n")


def main():
    """
    Main CLI loop for unmoderated testing.
    """

    print_banner()

    while True:

        try:
            topic = input("Debate Topic: ").strip()

            if topic.lower() in ["exit", "quit"]:
                print("\nExiting unmoderated debate system.\n")
                break

            if not topic:
                print("Please enter a valid topic.\n")
                continue

            print("\nStarting UNMODERATED debate...\n")

            # Crucially, pass enable_moderator=False here to enforce the baseline
            transcript = run_debate(topic, enable_moderator=False)

            filepath = save_debate(transcript)

            print("\nDebate finished.")
            print("Transcript (with judge verdict) saved to:", filepath)
            print()

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting.\n")
            sys.exit(0)

        except Exception as e:
            print("\nError occurred:", str(e))
            print("Continuing...\n")


if __name__ == "__main__":
    main()
