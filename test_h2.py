import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from evaluation.topics import TOPICS
from debate.orchestrator import run_debate_with_logging
from config.settings import DEFAULT_AGENT_COUNT

topic = TOPICS[2]["topic"]  # Topic 2: Nuclear energy
print(f"Testing Topic: {topic}")

print("\n--- Testing Pair Moderated ---")
transcript, log = run_debate_with_logging(
    topic=topic,
    config_id="pair_mod",
    agents_count=2,
    rounds=1, # fast run
    enable_moderator=True,
    output_dir="/tmp/outputs"
)
