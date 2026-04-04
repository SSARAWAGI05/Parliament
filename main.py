"""
Main entry point for the Multi-Agent Debate System
"""

import os
import sys
from datetime import datetime

from debate.orchestrator import run_debate
from config.settings import OUTPUT_DIR


def ensure_output_dir():
    """
    Ensure output directory exists.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_debate(transcript):
    """
    Save debate transcript to file.
    """
    ensure_output_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"debate_{timestamp}.txt"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(transcript)

    return filepath


def print_banner():
    """
    Print system banner.
    """
    print("\n" + "=" * 60)
    print(" Multi-Agent Debate System ")
    print("=" * 60)
    print("Type 'exit' to quit\n")


def main():
    """
    Main CLI loop.
    """

    print_banner()

    while True:

        try:
            topic = input("Debate Topic: ").strip()

            if topic.lower() in ["exit", "quit"]:
                print("\nExiting debate system.\n")
                break

            if not topic:
                print("Please enter a valid topic.\n")
                continue

            print("\nStarting debate...\n")

            transcript = run_debate(topic)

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