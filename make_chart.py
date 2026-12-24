"""Draw the win-loss ratio chart from results/ai_vs_ai_overall.csv."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("results/ai_vs_ai_overall.csv") as f:
    rows = list(csv.DictReader(f))

plt.figure(figsize=(8, 4.5))
plt.bar([r["heuristic"] for r in rows],
        [float(r["win_loss_ratio"]) for r in rows])
plt.ylabel("Win-loss ratio")
plt.title("Win-loss ratio of each heuristic")
plt.tight_layout()
plt.savefig("results/win_loss_ratio.png", dpi=150)
