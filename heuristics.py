"""Four heuristic evaluation functions for Connect Four.

Every heuristic has the signature   h(board, player) -> number
A larger value means the position is better for `player`.
The same function is used from both sides: the minimax search simply
evaluates the board from the point of view of the AI that is searching.
"""
from game import ROWS, COLS, EMPTY, opponent

# ---------------------------------------------------------------------------
# Shared helper: enumerate every window of four cells (69 windows in total)
# ---------------------------------------------------------------------------
def _build_windows():
    windows = []
    for r in range(ROWS):
        for c in range(COLS - 3):
            windows.append([(r, c + i) for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS):
            windows.append([(r + i, c) for i in range(4)])
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            windows.append([(r + i, c + i) for i in range(4)])
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            windows.append([(r - i, c + i) for i in range(4)])
    return windows


WINDOWS = _build_windows()


def _window_counts(board, window, player):
    mine = theirs = empty = 0
    opp = opponent(player)
    for r, c in window:
        v = board[r][c]
        if v == player:
            mine += 1
        elif v == opp:
            theirs += 1
        else:
            empty += 1
    return mine, theirs, empty


# ---------------------------------------------------------------------------
# H1: Positional (centre control)
# Each square has a weight equal to the number of 4-windows passing through it.
# ---------------------------------------------------------------------------
POSITION_WEIGHTS = [
    [3, 4, 5, 7, 5, 4, 3],
    [4, 6, 8, 10, 8, 6, 4],
    [5, 8, 11, 13, 11, 8, 5],
    [5, 8, 11, 13, 11, 8, 5],
    [4, 6, 8, 10, 8, 6, 4],
    [3, 4, 5, 7, 5, 4, 3],
]


def h1_positional(board, player):
    opp = opponent(player)
    score = 0
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] == player:
                score += POSITION_WEIGHTS[r][c]
            elif board[r][c] == opp:
                score -= POSITION_WEIGHTS[r][c]
    return score


# ---------------------------------------------------------------------------
# H2: Window / line-potential scoring
# Looks at all windows that can still become a four and rewards own
# 2s and 3s while penalising the opponent's.
# ---------------------------------------------------------------------------
def h2_window(board, player):
    score = 0
    for w in WINDOWS:
        mine, theirs, empty = _window_counts(board, w, player)
        if mine and theirs:
            continue  # dead window: nobody can complete it
        if mine == 3:
            score += 50
        elif mine == 2:
            score += 10
        elif mine == 1:
            score += 1
        if theirs == 3:
            score -= 80   # blocking is slightly more valuable than attacking
        elif theirs == 2:
            score -= 10
        elif theirs == 1:
            score -= 1
    return score


# ---------------------------------------------------------------------------
# H3: Threat based (open threes, immediate wins, row parity)
# A "threat" is an empty square that would complete a four for one side.
# Threats that can be reached sooner (lower row index from bottom) are worth
# more, and the parity rule from Connect Four theory is applied:
# Player 1 (first) profits from odd-row threats, Player 2 from even-row.
# ---------------------------------------------------------------------------
def _playable(board, r, c):
    """True if square (r, c) is empty and can be played on the next move."""
    return board[r][c] == EMPTY and (r == ROWS - 1 or board[r + 1][c] != EMPTY)


def h3_threats(board, player):
    from game import P1
    opp = opponent(player)
    score = 0
    for w in WINDOWS:
        for side, sign in ((player, 1), (opp, -1)):
            mine, theirs, empty = _window_counts(board, w, side)
            if mine == 3 and empty == 1:
                for r, c in w:
                    if board[r][c] == EMPTY:
                        row_from_bottom = ROWS - r          # 1..6
                        value = 40
                        if _playable(board, r, c):
                            value = 200                      # can be played now
                        else:
                            odd = row_from_bottom % 2 == 1
                            good_parity = odd if side == P1 else not odd
                            value = 90 if good_parity else 35
                        score += sign * value
    # small centre bonus as a tie-breaker
    centre = sum(1 for r in range(ROWS) if board[r][3] == player) \
        - sum(1 for r in range(ROWS) if board[r][3] == opp)
    return score + 3 * centre


# ---------------------------------------------------------------------------
# H4: Hybrid (weighted mixture of H1, H2 and H3 plus mobility)
# Mobility = number of playable columns that are not already "poisoned"
# (a move that lets the opponent win immediately on top of it).
# ---------------------------------------------------------------------------
def h4_hybrid(board, player):
    opp = opponent(player)
    base = 0.25 * h1_positional(board, player) \
        + 0.35 * h2_window(board, player) \
        + 0.40 * h3_threats(board, player)
    # Mobility: reward the number of columns that remain open.
    open_cols = sum(1 for c in range(COLS) if board[0][c] == EMPTY)
    return base + 1.5 * open_cols


HEURISTICS = {
    "H1_Positional": h1_positional,
    "H2_Window": h2_window,
    "H3_Threats": h3_threats,
    "H4_Hybrid": h4_hybrid,
}
