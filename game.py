"""Connect Four game engine (6 rows x 7 columns).

Board representation: a list of 6 rows (row 0 is the TOP), each a list of 7
cells. A cell holds 0 (empty), 1 (player 1) or 2 (player 2).
"""

ROWS, COLS = 6, 7
EMPTY, P1, P2 = 0, 1, 2

# Search the centre columns first: this gives alpha-beta better pruning.
COLUMN_ORDER = [3, 2, 4, 1, 5, 0, 6]


def new_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def copy_board(board):
    return [row[:] for row in board]


def opponent(player):
    return P2 if player == P1 else P1


def valid_moves(board):
    """Columns that are not full, centre-first."""
    return [c for c in COLUMN_ORDER if board[0][c] == EMPTY]


def drop_piece(board, col, player):
    """Drop a piece in `col`; returns the row it landed in."""
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            board[r][col] = player
            return r
    raise ValueError("column is full")


def undo_piece(board, row, col):
    board[row][col] = EMPTY


def is_full(board):
    return all(board[0][c] != EMPTY for c in range(COLS))


def has_won(board, player):
    """True if `player` has four in a row anywhere on the board."""
    b = board
    # horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if b[r][c] == b[r][c + 1] == b[r][c + 2] == b[r][c + 3] == player:
                return True
    # vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            if b[r][c] == b[r + 1][c] == b[r + 2][c] == b[r + 3][c] == player:
                return True
    # diagonal down-right
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if b[r][c] == b[r + 1][c + 1] == b[r + 2][c + 2] == b[r + 3][c + 3] == player:
                return True
    # diagonal up-right
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if b[r][c] == b[r - 1][c + 1] == b[r - 2][c + 2] == b[r - 3][c + 3] == player:
                return True
    return False


def is_terminal(board):
    return has_won(board, P1) or has_won(board, P2) or is_full(board)


def render(board):
    """Text rendering used by the human-vs-AI interface."""
    symbols = {EMPTY: ".", P1: "X", P2: "O"}
    lines = [" ".join(symbols[cell] for cell in row) for row in board]
    lines.append(" ".join(str(c + 1) for c in range(COLS)))
    return "\n".join(lines)
