"""Candidate-tour representation, initialization, and fitness evaluation."""
import random
from core.utils import KNIGHT_MOVES, is_valid_move

def count_valid_consecutive_moves(path):
    return sum(is_valid_move(*path[i], *path[i+1]) for i in range(len(path)-1))

def fitness(path, n):
    """Primary objective: maximize unique visited squares and legal transitions."""
    if not path:
        return 0
    unique = len(set(path))
    legal = count_valid_consecutive_moves(path)
    return unique * (n*n + 1) + legal

def build_candidate(n, start=(0, 0), rng=None):
    """Build a legal partial tour using randomized Warnsdorff move selection."""
    rng = rng or random
    path = [start]
    visited = {start}
    while len(path) < n*n:
        row, col = path[-1]
        options = [(row+dr, col+dc) for dr, dc in KNIGHT_MOVES]
        options = [p for p in options if 0 <= p[0] < n and 0 <= p[1] < n and p not in visited]
        if not options:
            break
        degrees = {}
        for p in options:
            onward = [(p[0]+dr, p[1]+dc) for dr, dc in KNIGHT_MOVES]
            degrees[p] = sum(0 <= q[0] < n and 0 <= q[1] < n and q not in visited and q != p for q in onward)
        minimum = min(degrees.values())
        best_options = [p for p in options if degrees[p] <= minimum + 1]
        nxt = rng.choice(best_options)
        path.append(nxt)
        visited.add(nxt)
    return path
