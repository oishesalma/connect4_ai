"""Summarise results/human_vs_ai.csv (created by play_human.py)."""
import csv
from collections import defaultdict

stats = defaultdict(lambda: {"human_win": 0, "ai_win": 0, "draw": 0})
with open("results/human_vs_ai.csv") as f:
    for row in csv.DictReader(f):
        stats[row["heuristic"]][row["result"]] += 1
print(f"{'Heuristic':15s} {'Human W':>8s} {'AI W':>6s} {'Draws':>6s}")
for name, s in stats.items():
    print(f"{name:15s} {s['human_win']:8d} {s['ai_win']:6d} {s['draw']:6d}")
