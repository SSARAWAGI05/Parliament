import json
import os
import csv
from datetime import datetime
from evaluation.metrics import compute_comparison_summary

BASE_DIR = "/Volumes/SARAWAGI/Projects/SingleAgentDebate/Modular_Copy/outputs/experiments"
CONFIGS = ["multi_mod", "multi_unmod", "pair_mod", "pair_unmod", "zero_shot"]

all_summaries = []

for config in CONFIGS:
    log_dir = os.path.join(BASE_DIR, config, "logs")
    if not os.path.exists(log_dir):
        continue
    
    # Get latest json
    files = [f for f in os.listdir(log_dir) if f.endswith(".json")]
    if not files:
        continue
    
    latest_file = sorted(files)[-1]
    with open(os.path.join(log_dir, latest_file), 'r') as f:
        log_data = json.load(f)
    
    summary = compute_comparison_summary(log_data)
    all_summaries.append(summary)

if all_summaries:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(BASE_DIR, f"experiment_summary_rebuilt_{timestamp}.csv")
    
    keys = all_summaries[0].keys()
    with open(output_path, 'w', newline='') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(all_summaries)
    
    print(f"✅ Rebuilt summary saved to: {output_path}")
