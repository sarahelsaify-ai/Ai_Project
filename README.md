# Knight's Tour Problem Solver — Project 13

A Python application that explores the Knight's Tour problem using three approaches:
1. Backtracking Search
2. Genetic Algorithm (GA)
3. Memetic Algorithm (MA)

The user can select a board size, run a solver, view the numbered knight path, inspect execution time and solution status, and compare saved algorithm runs.

## Project structure

```text
knights-tour-project/
├── algorithms/
│   ├── backtracking.py
│   ├── ga_fitness.py
│   ├── genetic_algorithm.py
│   └── memetic_algorithm.py
├── core/
│   ├── board.py
│   └── utils.py
├── gui/
│   ├── comparison.py
│   ├── interface.py
│   └── visualization.py
├── tests/
│   └── test_project.py
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer recommended.
- Tkinter (normally included with standard Python installations).
- No third-party Python packages are required.

## Run the application

Open a terminal in the project root and run:

```bash
python main.py
```

On some systems, use `python3 main.py`.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## How the modules connect

- `core/board.py` manages the board, visited squares, and path.
- `core/utils.py` contains shared knight-move rules and tour validation.
- `algorithms/backtracking.py` uses depth-first recursion and a Warnsdorff-style move ordering heuristic.
- `algorithms/ga_fitness.py` creates candidate paths and scores their fitness.
- `algorithms/genetic_algorithm.py` evolves candidate paths through selection, crossover, and mutation.
- `algorithms/memetic_algorithm.py` adds local search to GA-style evolution.
- `gui/visualization.py` draws the board and numbered path.
- `gui/comparison.py` summarizes and plots execution-time comparisons.
- `gui/interface.py` connects user controls, solvers, and visualization.
- `main.py` starts the GUI.

## Common solver result format

All solvers return a dictionary with a common core:
- `algorithm`: algorithm name
- `success`: whether a complete valid tour was found
- `path`: ordered list of `(row, column)` coordinates
- `execution_time`: elapsed wall-clock time in seconds
- `iterations`: generation count or recursive-call count, as applicable
- `message`: human-readable status

GA and MA also return `generations` and `history`. Backtracking additionally returns `events`.

## Important notes for the demonstration

- A complete tour on an `n × n` board contains exactly `n²` distinct squares.
- Every pair of consecutive coordinates must be a legal knight move.
- Not every board size has a tour. The standard closed-form exceptions include 1×1 as a trivial tour and no tour for 2×2, 3×3, and 4×4.
- Backtracking is an exact search but can become very slow as board size grows. The GUI asks before running it on boards larger than 6×6.
- GA and MA are stochastic heuristics: they may return a partial path rather than a complete tour within the configured generation budget. A failed heuristic run is not proof that no tour exists.
- For a fair performance comparison, use the same board size and document the population size, generation limit, crossover rate, and mutation rate. Run stochastic algorithms multiple times and compare averages when preparing final experimental results.

## Suggested presentation flow

1. Introduce the Knight's Tour problem.
2. Explain the shared board representation and move validation.
3. Explain Backtracking and its search-order heuristic.
4. Explain GA: candidate paths, fitness, selection, crossover, and mutation.
5. Explain MA: GA evolution plus local search.
6. Demonstrate the GUI with a small board.
7. Show the numbered path and explain how validity is checked.
8. Compare execution times while discussing the limitations of stochastic algorithms and exponential search.


## GUI theme and animation

The GUI uses a light ivory-and-teal palette. After a solver returns a path, the
GUI replays that path: the knight is interpolated between consecutive square
centres with smoothstep easing and approximately 60 FPS updates. Animation
frames move the existing Canvas knight items rather than redrawing the entire
board. The solver execution time excludes this replay animation. The comparison
window uses the same light visual theme and warns when saved runs use different
board sizes.

For odd board sizes greater than 1, a complete path must start on the majority
checkerboard colour. Backtracking checks this condition before searching. The
GUI currently uses the top-left square as its fixed starting square.
