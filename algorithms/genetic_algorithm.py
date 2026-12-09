"""Genetic Algorithm: tournament selection, order-preserving path crossover, mutation."""
import random, time
from core.utils import KNIGHT_MOVES, is_valid_tour, validate_start
from algorithms.ga_fitness import build_candidate, fitness

def crossover(parent_a, parent_b, n, start=(0, 0), rng=None):
    rng = rng or random
    if len(parent_a) < 2:
        return build_candidate(n, start, rng)
    cut = rng.randrange(1, len(parent_a))
    child = parent_a[:cut]
    used = set(child)
    for square in parent_b:
        if square in used:
            continue
        last = child[-1]
        if (abs(square[0]-last[0]), abs(square[1]-last[1])) in ((1, 2), (2, 1)):
            child.append(tuple(square))
            used.add(tuple(square))
    # Extend the legal prefix greedily/randomly.
    extended = child[:]
    while len(extended) < n*n:
        r, c = extended[-1]
        used = set(extended)
        options = [(r+dr, c+dc) for dr, dc in KNIGHT_MOVES
                   if 0 <= r+dr < n and 0 <= c+dc < n and (r+dr, c+dc) not in used]
        if not options:
            break
        rng.shuffle(options)
        options.sort(key=lambda p: sum(
            0 <= p[0]+dr < n and 0 <= p[1]+dc < n and (p[0]+dr, p[1]+dc) not in used
            for dr, dc in KNIGHT_MOVES))
        extended.append(options[0])
    return extended

def mutate(path, n, start=(0, 0), rng=None):
    rng = rng or random
    if len(path) <= 1:
        return build_candidate(n, start, rng)
    cut = rng.randrange(1, len(path))
    prefix = path[:cut]
    # Regrow from the prefix endpoint, keeping all existing squares.
    used = set(prefix)
    result = prefix[:]
    while len(result) < n*n:
        r, c = result[-1]
        options = [(r+dr, c+dc) for dr, dc in KNIGHT_MOVES
                   if 0 <= r+dr < n and 0 <= c+dc < n and (r+dr, c+dc) not in used]
        if not options:
            break
        rng.shuffle(options)
        options.sort(key=lambda p: sum(
            0 <= p[0]+dr < n and 0 <= p[1]+dc < n and (p[0]+dr, p[1]+dc) not in used
            for dr, dc in KNIGHT_MOVES))
        nxt = options[0]
        result.append(nxt); used.add(nxt)
    return result

def genetic_algorithm(n, population_size=60, generations=250, mutation_rate=0.25,
                      crossover_rate=0.85, start=(0, 0), cancelled=lambda: False,
                      progress=None, seed=None):
    validate_start(n, start)
    if population_size < 2 or generations < 0:
        raise ValueError("population_size must be at least 2 and generations cannot be negative.")
    if not 0 <= mutation_rate <= 1 or not 0 <= crossover_rate <= 1:
        raise ValueError("Mutation and crossover rates must be between 0 and 1.")
    rng = random.Random(seed)
    started = time.perf_counter()
    if n == 1:
        path = [start]
        return _result(path, n, 0, 0, started, [{"generation": 0, "best_length": 1}], "Genetic Algorithm")
    population = [build_candidate(n, start, rng) for _ in range(population_size)]
    best = max(population, key=lambda p: fitness(p, n))[:]
    history = []
    completed = 0
    for generation in range(1, generations+1):
        if cancelled():
            break
        population.sort(key=lambda p: fitness(p, n), reverse=True)
        if fitness(population[0], n) > fitness(best, n):
            best = population[0][:]
        completed = generation
        history.append({"generation": generation, "best_length": len(best)})
        if progress:
            progress(generation, len(best))
        if is_valid_tour(best, n):
            break
        elite_count = max(1, population_size // 10)
        new_population = [p[:] for p in population[:elite_count]]
        def select():
            contenders = rng.sample(population, min(4, len(population)))
            return max(contenders, key=lambda p: fitness(p, n))
        while len(new_population) < population_size:
            p1, p2 = select(), select()
            child = crossover(p1, p2, n, start, rng) if rng.random() < crossover_rate else p1[:]
            if rng.random() < mutation_rate:
                child = mutate(child, n, start, rng)
            new_population.append(child)
        population = new_population
    return _result(best, n, completed, len(history), started, history, "Genetic Algorithm")

def _result(path, n, generations, iterations, started, history, name):
    success = is_valid_tour(path, n)
    return {"algorithm": name, "success": success, "path": path[:],
            "execution_time": time.perf_counter()-started, "iterations": iterations,
            "generations": generations, "history": history,
            "message": "Complete tour found." if success else "Best partial tour returned; no complete tour found."}
