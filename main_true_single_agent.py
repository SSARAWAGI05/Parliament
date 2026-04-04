"""
Main entry point for the TRUE SINGLE AGENT baseline.
Uses one agent with retrieval grounding, but no debate or moderator.
"""

import os
import sys
from datetime import datetime

from core.router import router
from llm.model_client import safe_generate
from config.settings import DEFAULT_TEMPERATURE
from debate.agents import DebateAgent, AFFIRMATIVE_PERSONAS

OUTPUT_DIR = "outputs/true_single_agent"


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_speech(transcript):
    ensure_output_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"speech_zero_shot_{timestamp}.txt"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(transcript)

    return filepath


def generate_zero_shot_speech(topic):
    endpoint = router.next_endpoint()
    print(f"Using endpoint: {endpoint}")
    single_agent = DebateAgent(1, "AFFIRMATIVE", AFFIRMATIVE_PERSONAS[0])
    evidence = single_agent.gather_evidence(topic)

    prompt = f"""
You are an expert speechwriter and academic researcher. 
Write a comprehensive, masterful speech taking a clear stance (either supporting or opposing) on the following topic:
{topic}

AVAILABLE EVIDENCE

{evidence}

Your speech MUST follow a structured, academic format to serve as a high-quality benchmark:
   - **Introduction:** A powerful opening that clearly states your position and the core thesis.
   - **Constructive arguments:** Present your most powerful distinct arguments as clear, logical pillars.
   - **Empirical Grounding:** Explicitly integrate strong empirical evidence, studies, and citations to demonstrate unshakeable factual backing.
   - **Dismantling the Opposition:** Create a devastating rebuttal section predicting and dismantling the strongest arguments the opposing side would make.
   - **Conclusion:** A resounding, persuasive closing that cements your point.

The tone must be immensely persuasive, logically airtight, and academically rigorous.
Use the evidence block as the only factual source of truth.
Every factual claim must cite an identifier already present in the evidence block.
If the evidence is weak or incomplete, switch to cautious logical reasoning instead of inventing facts.
Do NOT include any meta-commentary, introductory greetings like 'Here is a speech', or placeholder text. Output ONLY the speech itself.
"""

    return safe_generate(
        prompt,
        endpoint=endpoint,
        temperature=DEFAULT_TEMPERATURE,
        min_words=300,
        min_sentences=8
    )


def print_banner():
    print("\n" + "=" * 60)
    print(" True Single-Agent (RETRIEVAL BASELINE) ")
    print("=" * 60)
    print("This mode uses a single agent with retrieval grounding.")
    print("No debate, no moderation, no judging.")
    print("Type 'exit' to quit\n")


def main():
    print_banner()

    while True:
        try:
            topic = input("Topic: ").strip()

            if topic.lower() in ["exit", "quit"]:
                print("\nExiting single-agent baseline.\n")
                break

            if not topic:
                continue

            print("\nGenerating TRUE SINGLE-AGENT benchmark speech...\n")
            
            speech = generate_zero_shot_speech(topic)

            if not speech:
                print("⚠ Failed to generate speech.")
                continue

            filepath = save_speech(speech)

            print("\nSpeech generation finished.")
            print("Zero-shot speech saved to:", filepath)
            print()

        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Exiting.\n")
            sys.exit(0)
        except Exception as e:
            print("\nError occurred:", str(e))
            print("Continuing...\n")


if __name__ == "__main__":
    main()
