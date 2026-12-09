"""Depth-first backtracking solver with Warnsdorff-style move ordering."""
import time
from core.board import KnightBoard
from core.utils import get_valid_moves, validate_start

def solve_backtracking(board, row, col, stats, callback=None, cancelled=None):
    if cancelled and cancelled():
        return False
    stats["calls"] += 1
    board.visit_square(row, col)
    event = {"type": "visit", "position": (row, col), "step": len(board.path)}
    stats["events"].append(event)
    if callback:
        callback(event)
    if board.is_tour_complete():
        return True

    # Try the most constrained next square first; this is a search-order heuristic.
    moves = get_valid_moves(board, row, col)
    def onward_degree(pos):
        board.visit_square(*pos)
        degree = len(get_valid_moves(board, *pos))
        board.unvisit_square(*pos)
        return degree
    moves.sort(key=onward_degree)

    for nr, nc in moves:
        if solve_backtracking(board, nr, nc, stats, callback, cancelled):
            return True

    board.unvisit_square(row, col)
    event = {"type": "backtrack", "position": (row, col), "step": len(board.path)}
    stats["events"].append(event)
    if callback:
        callback(event)
    return False

def run_backtracking(n, start_row=0, start_col=0, callback=None, cancelled=lambda: False):
    validate_start(n, (start_row, start_col))
    start_time = time.perf_counter()
    # On an odd-sized board, one checkerboard colour has exactly one extra
    # square. A Hamiltonian knight path must start and end on that majority
    # colour; otherwise a complete tour is mathematically impossible.
    if n > 1 and n % 2 == 1 and (start_row + start_col) % 2 != 0:
        return {
            "algorithm": "Backtracking",
            "success": False,
            "path": [],
            "execution_time": time.perf_counter() - start_time,
            "iterations": 0,
            "events": [],
            "message": "No complete tour is possible from this starting square: it is on the minority checkerboard colour.",
        }
    board = KnightBoard(n)
    stats = {"calls": 0, "events": []}
    # Cancellation is checked through the callback-compatible event loop.
    def wrapped(event):
        if callback:
            callback(event)
    success = solve_backtracking(board, start_row, start_col, stats, wrapped, cancelled)
    was_cancelled = bool(cancelled())
    elapsed = time.perf_counter() - start_time
    return {
        "algorithm": "Backtracking",
        "success": success,
        "path": board.path.copy(),
        "execution_time": elapsed,
        "iterations": stats["calls"],
        "events": stats["events"],
        "cancelled": was_cancelled,
        "message": ("Search cancelled." if was_cancelled else
                    "Complete tour found." if success else
                    "No tour found from this starting square."),
    }
