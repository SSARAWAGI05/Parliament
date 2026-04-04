"""
Main entry point for the SINGLE AGENT Multi-Agent Debate System (Unmoderated)
Used for ablation studies: 1 AFF vs 1 NEG (No team dynamic, no fact-checking).
"""

import os
import sys
from datetime import datetime
from debate.orchestrator import run_debate

OUTPUT_DIR = "outputs/single_agent_unmoderated"


def ensure_output_dir():
    """
    Ensure output directory exists for single-agent unmoderated runs.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_debate(transcript):
    """
    Save debate transcript to file in the specific directory.
    """
    ensure_output_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"debate_single_agent_unmod_{timestamp}.txt"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(transcript)

    return filepath


def print_banner():
    """
    Print single-agent unmoderated system banner.
    """
    print("\n" + "=" * 60)
    print(" Single-Agent Debate System (UNMODERATED BASELINE) ")
    print("=" * 60)
    print("This mode uses 1 AFF and 1 NEG agent. Moderator is DISABLED.")
    print("Type 'exit' to quit\n")


def main():
    """
    Main CLI loop for single-agent unmoderated testing.
    """

    print_banner()

    while True:

        try:
            topic = input("Debate Topic: ").strip()

            if topic.lower() in ["exit", "quit"]:
                print("\nExiting single-agent unmoderated system.\n")
                break

            if not topic:
                print("Please enter a valid topic.\n")
                continue

            print("\nStarting SINGLE-AGENT UNMODERATED debate...\n")

            # agents_count=2 means 1 AFF vs 1 NEG
            # enable_moderator=False forces the moderator off
            transcript = run_debate(topic, agents_count=2, enable_moderator=False)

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
