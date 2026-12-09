"""Shared knight-move rules and tour validation."""
KNIGHT_MOVES = (
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (2, -1), (1, -2), (-1, -2), (-2, -1),
)

def is_valid_move(row1, col1, row2, col2):
    dr, dc = abs(row1-row2), abs(col1-col2)
    return (dr, dc) in ((1, 2), (2, 1))

def get_valid_moves(board, row, col):
    moves = []
    for dr, dc in KNIGHT_MOVES:
        nr, nc = row+dr, col+dc
        if board.is_inside_board(nr, nc) and not board.is_visited(nr, nc):
            moves.append((nr, nc))
    return moves

def is_valid_tour(path, n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        return False
    if not isinstance(path, (list, tuple)) or len(path) != n*n:
        return False
    normalized = []
    for square in path:
        if not (isinstance(square, (tuple, list)) and len(square) == 2
                and all(isinstance(value, int) and not isinstance(value, bool)
                        for value in square)):
            return False
        row, col = square
        if not (0 <= row < n and 0 <= col < n):
            return False
        normalized.append((row, col))
    if len(set(normalized)) != n*n:
        return False
    return all(is_valid_move(*normalized[i], *normalized[i+1])
               for i in range(len(normalized)-1))

def validate_start(n, start):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("Board size n must be a positive integer.")
    if not (isinstance(start, (tuple, list)) and len(start) == 2
            and all(isinstance(value, int) and not isinstance(value, bool)
                    for value in start)):
        raise ValueError("Starting square must contain two integer coordinates.")
    if not (0 <= start[0] < n and 0 <= start[1] < n):
        raise ValueError("Starting square must be inside the board.")
