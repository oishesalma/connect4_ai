"""AI vs AI experiments.

For every pair of heuristics we play 100 games (50 with each side moving
first).  Each heuristic is also played 100 times against a random baseline.
Results are written to results/ as CSV and JSON files.
"""
import csv, json, os, random, sys, time
from itertools import combinations
from multiprocessing import Pool

from game import new_board, valid_moves, drop_piece, has_won, is_full, P1, P2
from heuristics import HEURISTICS
from minimax import Agent, RandomAgent

DEPTH = 4
GAMES_PER_PAIR = 100
SEED = 2026
MAX_SECONDS = int(os.environ.get('MAX_SECONDS', 10**9))


def make_agent(name, depth, rng):
    if name == "Random":
        return RandomAgent(rng)
    return Agent(name, HEURISTICS[name], depth, rng)


def play_game(agent1, agent2):
    """agent1 plays P1 (moves first). Returns (winner 1/2/0, moves)."""
    board = new_board()
    agents = {P1: agent1, P2: agent2}
    player, moves = P1, 0
    while True:
        col = agents[player].choose_move(board, player)
        drop_piece(board, col, player)
        moves += 1
        if has_won(board, player):
            return player, moves
        if is_full(board):
            return 0, moves
        player = P2 if player == P1 else P1


def run_match(args):
    """100 games between two named agents; sides alternate each game."""
    name_a, name_b, depth_a, depth_b, games, seed = args
    rng = random.Random(seed)
    a = make_agent(name_a, depth_a, rng)
    b = make_agent(name_b, depth_b, rng)
    rows = []
    t0 = time.time()
    for g in range(games):
        a_first = (g % 2 == 0)
        if a_first:
            winner, moves = play_game(a, b)
            a_result = "win" if winner == P1 else "loss" if winner == P2 else "draw"
        else:
            winner, moves = play_game(b, a)
            a_result = "win" if winner == P2 else "loss" if winner == P1 else "draw"
        rows.append({"game": g + 1, "first_player": name_a if a_first else name_b,
                     "result_for_A": a_result, "moves": moves})
    return {"A": name_a, "B": name_b, "depth_A": depth_a, "depth_B": depth_b,
            "rows": rows, "seconds": time.time() - t0,
            "nodes_A": getattr(a, "total_nodes", 0), "moves_A": getattr(a, "total_moves", 0),
            "nodes_B": getattr(b, "total_nodes", 0), "moves_B": getattr(b, "total_moves", 0)}


def summarise(rows):
    w = sum(r["result_for_A"] == "win" for r in rows)
    l = sum(r["result_for_A"] == "loss" for r in rows)
    d = sum(r["result_for_A"] == "draw" for r in rows)
    return w, l, d


def main():
    os.makedirs("results", exist_ok=True)
    names = list(HEURISTICS)
    jobs = []
    seed = SEED
    for a, b in combinations(names, 2):
        seed += 1
        jobs.append((a, b, DEPTH, DEPTH, GAMES_PER_PAIR, seed))
    for a in names:
        seed += 1
        jobs.append((a, "Random", DEPTH, 0, GAMES_PER_PAIR, seed))

    # Each match is cached on disk, so an interrupted run can be resumed.
    os.makedirs("results/cache", exist_ok=True)
    matches = []
    budget_start = time.time()
    for job in jobs:
        cache = f"results/cache/{job[0]}_vs_{job[1]}.json"
        if os.path.exists(cache):
            matches.append(json.load(open(cache)))
            continue
        if time.time() - budget_start > MAX_SECONDS:
            print("Time budget reached; run again to continue.")
            return
        m = run_match(job)
        json.dump(m, open(cache, "w"))
        matches.append(m)
        print("finished", job[0], "vs", job[1], round(m["seconds"]), "s", flush=True)

    # ---- per-game log
    with open("results/ai_vs_ai_games.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["agent_A", "agent_B", "game", "first_player", "result_for_A", "moves"])
        for m in matches:
            for r in m["rows"]:
                wr.writerow([m["A"], m["B"], r["game"], r["first_player"], r["result_for_A"], r["moves"]])

    # ---- pairwise summary
    pair_rows = []
    totals = {n: {"W": 0, "L": 0, "D": 0, "moves": 0, "games": 0, "nodes": 0, "searches": 0} for n in names}
    for m in matches:
        w, l, d = summarise(m["rows"])
        avg_moves = sum(r["moves"] for r in m["rows"]) / len(m["rows"])
        pair_rows.append({"A": m["A"], "B": m["B"], "A_wins": w, "B_wins": l, "draws": d,
                          "avg_game_length": round(avg_moves, 1), "seconds": round(m["seconds"], 1)})
        if m["B"] != "Random":
            for name, wins, losses in ((m["A"], w, l), (m["B"], l, w)):
                t = totals[name]
                t["W"] += wins; t["L"] += losses; t["D"] += d; t["games"] += len(m["rows"])
            totals[m["A"]]["nodes"] += m["nodes_A"]; totals[m["A"]]["searches"] += m["moves_A"]
            totals[m["B"]]["nodes"] += m["nodes_B"]; totals[m["B"]]["searches"] += m["moves_B"]

    with open("results/ai_vs_ai_pairs.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(pair_rows[0]))
        wr.writeheader(); wr.writerows(pair_rows)

    # ---- overall summary per heuristic
    overall = []
    for n, t in totals.items():
        ratio = t["W"] / t["L"] if t["L"] else float("inf")
        overall.append({"heuristic": n, "games": t["games"], "wins": t["W"], "losses": t["L"],
                        "draws": t["D"], "win_loss_ratio": round(ratio, 2) if ratio != float("inf") else "inf",
                        "win_rate_pct": round(100 * t["W"] / t["games"], 1),
                        "avg_nodes_per_move": round(t["nodes"] / max(1, t["searches"]))})
    with open("results/ai_vs_ai_overall.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(overall[0]))
        wr.writeheader(); wr.writerows(overall)

    random_rows = [r for r in pair_rows if r["B"] == "Random"]
    json.dump({"depth": DEPTH, "games_per_pair": GAMES_PER_PAIR, "pairs": pair_rows,
               "overall": overall}, open("results/ai_vs_ai_summary.json", "w"), indent=2)

    print("Pairwise results (A wins / B wins / draws):")
    for r in pair_rows:
        print(f"  {r['A']:14s} vs {r['B']:14s} {r['A_wins']:3d} / {r['B_wins']:3d} / {r['draws']:3d}   avg length {r['avg_game_length']}")
    print("\nOverall (excluding random baseline):")
    for o in overall:
        print(" ", o)


if __name__ == "__main__":
    main()
