"""Depth-limited minimax with alpha-beta pruning for Connect Four."""
import math
import random
from game import (valid_moves, drop_piece, undo_piece, has_won, is_full,
                  opponent)

WIN_SCORE = 1_000_000


class Agent:
    """An adversarial-search agent.

    heuristic : function(board, player) -> float used at the depth limit
    depth     : look-ahead depth in plies (moves by either player)
    rng       : random.Random instance used only to break ties between
                equally scored moves (so repeated games are not identical)
    """

    def __init__(self, name, heuristic, depth=4, rng=None):
        self.name = name
        self.heuristic = heuristic
        self.depth = depth
        self.rng = rng or random.Random()
        self.nodes = 0          # nodes visited in the latest search
        self.total_nodes = 0
        self.total_moves = 0

    # ------------------------------------------------------------------
    def choose_move(self, board, player):
        self.nodes = 0
        best_score = -float("inf")
        best_moves = []
        alpha, beta = -float("inf"), float("inf")
        for col in valid_moves(board):
            row = drop_piece(board, col, player)
            # Search just below alpha so that equal scores are exact ties,
            # not upper bounds left over from pruning.
            score = self._minimax(board, self.depth - 1,
                                  math.nextafter(alpha, -math.inf), beta,
                                  False, player)
            undo_piece(board, row, col)
            if score > best_score:
                best_score, best_moves = score, [col]
            elif score == best_score:
                best_moves.append(col)
            alpha = max(alpha, best_score)
        self.total_nodes += self.nodes
        self.total_moves += 1
        return self.rng.choice(best_moves)

    # ------------------------------------------------------------------
    def _minimax(self, board, depth, alpha, beta, maximizing, me):
        self.nodes += 1
        opp = opponent(me)
        if has_won(board, me):
            return WIN_SCORE + depth          # faster wins score higher
        if has_won(board, opp):
            return -WIN_SCORE - depth         # slower losses score higher
        if is_full(board):
            return 0
        if depth == 0:
            return self.heuristic(board, me)

        moves = valid_moves(board)
        if maximizing:
            value = -float("inf")
            for col in moves:
                row = drop_piece(board, col, me)
                value = max(value, self._minimax(board, depth - 1, alpha, beta,
                                                 False, me))
                undo_piece(board, row, col)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break                     # beta cut-off
            return value
        else:
            value = float("inf")
            for col in moves:
                row = drop_piece(board, col, opp)
                value = min(value, self._minimax(board, depth - 1, alpha, beta,
                                                 True, me))
                undo_piece(board, row, col)
                beta = min(beta, value)
                if alpha >= beta:
                    break                     # alpha cut-off
            return value


class RandomAgent:
    """Baseline opponent that plays a random legal move."""

    def __init__(self, rng=None):
        self.name = "Random"
        self.rng = rng or random.Random()
        self.total_nodes = 0
        self.total_moves = 0

    def choose_move(self, board, player):
        return self.rng.choice(valid_moves(board))
