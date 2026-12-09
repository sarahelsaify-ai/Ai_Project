"""Memetic Algorithm: GA evolution plus local improvement of candidate paths."""
import random, time
from core.utils import KNIGHT_MOVES, is_valid_tour, validate_start
from algorithms.ga_fitness import build_candidate, fitness
from algorithms.genetic_algorithm import crossover, mutate

def local_search(path, n, trials=4, start=(0, 0), rng=None):
    rng = rng or random
    best = path[:]
    if is_valid_tour(best, n) or len(best) < 2:
        return best
    cuts = list(range(1, len(best)))
    rng.shuffle(cuts)
    for cut in cuts[:min(trials, len(cuts))]:
        candidate = best[:cut]
        used = set(candidate)
        while len(candidate) < n*n:
            r, c = candidate[-1]
            options = [(r+dr, c+dc) for dr, dc in KNIGHT_MOVES
                       if 0 <= r+dr < n and 0 <= c+dc < n and (r+dr, c+dc) not in used]
            if not options:
                break
            rng.shuffle(options)
            options.sort(key=lambda p: sum(
                0 <= p[0]+dr < n and 0 <= p[1]+dc < n and (p[0]+dr, p[1]+dc) not in used
                for dr, dc in KNIGHT_MOVES))
            nxt = options[0]
            candidate.append(nxt); used.add(nxt)
        if fitness(candidate, n) > fitness(best, n):
            best = candidate
        if is_valid_tour(best, n):
            break
    return best

def memetic_algorithm(n, population_size=60, generations=250, crossover_rate=0.85,
                      mutation_rate=0.25, elitism=4, local_search_trials=4,
                      start=(0, 0), cancelled=lambda: False, progress=None, seed=None):
    validate_start(n, start)
    if population_size < 2 or generations < 0:
        raise ValueError("population_size must be at least 2 and generations cannot be negative.")
    if not 0 <= crossover_rate <= 1 or not 0 <= mutation_rate <= 1:
        raise ValueError("Crossover and mutation rates must be between 0 and 1.")
    rng = random.Random(seed)
    started = time.perf_counter()
    if n == 1:
        return {"algorithm":"Memetic Algorithm","success":True,"path":[start],
                "execution_time":time.perf_counter()-started,"iterations":0,
                "generations":0,"history":[],"message":"Complete tour found."}
    population = [local_search(build_candidate(n, start, rng), n, local_search_trials, start, rng)
                  for _ in range(population_size)]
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
        history.append({"generation":generation,"best_length":len(best)})
        if progress:
            progress(generation, len(best))
        if is_valid_tour(best, n):
            break
        keep = min(max(1, elitism), population_size)
        next_population = [p[:] for p in population[:keep]]
        def select():
            return max(rng.sample(population, min(4, len(population))),
                       key=lambda p: fitness(p, n))
        while len(next_population) < population_size:
            p1, p2 = select(), select()
            child = crossover(p1, p2, n, start, rng) if rng.random() < crossover_rate else p1[:]
            if rng.random() < mutation_rate:
                child = mutate(child, n, start, rng)
            child = local_search(child, n, local_search_trials, start, rng)
            next_population.append(child)
        population = next_population
    success = is_valid_tour(best, n)
    return {"algorithm":"Memetic Algorithm","success":success,"path":best,
            "execution_time":time.perf_counter()-started,"iterations":len(history),
            "generations":completed,"history":history,
            "message":"Complete tour found." if success else "Best partial tour returned; no complete tour found."}
