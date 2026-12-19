"""Look-ahead study: the best heuristic (H4) at depth 2, 4 and 6 against H2
at depth 4. Shows how deeper look-ahead changes the result and the cost."""
import json, random, time
from run_experiments import run_match, summarise

results = []
for i, depth in enumerate((2, 4, 6)):
    games = 40 if depth == 6 else 100
    m = run_match(("H4_Hybrid", "H2_Window", depth, 4, games, 777 + i))
    w, l, d = summarise(m["rows"])
    results.append({"depth_H4": depth, "games": games, "H4_wins": w, "H2_wins": l,
                    "draws": d, "avg_nodes_per_move": round(m["nodes_A"] / max(1, m["moves_A"])),
                    "seconds": round(m["seconds"], 1)})
    print(results[-1], flush=True)
json.dump(results, open("results/depth_study.json", "w"), indent=2)
