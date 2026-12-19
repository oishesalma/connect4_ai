"""Human vs AI gameplay.

Usage:  python play_human.py
You choose the heuristic and whether you move first. Every finished game is
appended to results/human_vs_ai.csv so the scores can be reported honestly.
"""
import csv, os, random
from game import (new_board, valid_moves, drop_piece, has_won, is_full,
                  render, P1, P2, COLS)
from heuristics import HEURISTICS
from minimax import Agent

LOG = "results/human_vs_ai.csv"
DEPTH = 4


def ask_column(board):
    legal = [c + 1 for c in valid_moves(board)]
    while True:
        text = input(f"Your move, choose a column {sorted(legal)}: ").strip()
        if text.isdigit() and int(text) in legal:
            return int(text) - 1
        print("Invalid move, try again.")


def play(heuristic_name, human_first):
    ai = Agent(heuristic_name, HEURISTICS[heuristic_name], DEPTH, random.Random())
    human, ai_player = (P1, P2) if human_first else (P2, P1)
    board, player, moves = new_board(), P1, 0
    print("\nYou are", "X" if human == P1 else "O", "| AI is", "X" if ai_player == P1 else "O")
    while True:
        print("\n" + render(board) + "\n")
        col = ask_column(board) if player == human else ai.choose_move(board, player)
        if player != human:
            print(f"AI ({heuristic_name}) plays column {col + 1}")
        drop_piece(board, col, player)
        moves += 1
        if has_won(board, player):
            print("\n" + render(board))
            result = "human_win" if player == human else "ai_win"
            break
        if is_full(board):
            result = "draw"
            break
        player = P2 if player == P1 else P1
    print({"human_win": "You win!", "ai_win": "The AI wins.", "draw": "Draw."}[result])
    return result, moves


def main():
    os.makedirs("results", exist_ok=True)
    names = list(HEURISTICS)
    new = not os.path.exists(LOG)
    while True:
        print("\nHeuristics:", ", ".join(f"{i + 1}={n}" for i, n in enumerate(names)))
        choice = input("Choose heuristic number (q to quit): ").strip()
        if choice.lower() == "q":
            break
        if not (choice.isdigit() and 1 <= int(choice) <= len(names)):
            continue
        name = names[int(choice) - 1]
        first = input("Do you want to move first? (y/n): ").strip().lower() == "y"
        result, moves = play(name, first)
        with open(LOG, "a", newline="") as f:
            wr = csv.writer(f)
            if new:
                wr.writerow(["heuristic", "human_first", "result", "moves"])
                new = False
            wr.writerow([name, first, result, moves])


if __name__ == "__main__":
    main()
