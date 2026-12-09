# Final Project Audit — Knight's Tour (Light Teal Edition)

## Scope
This audit was run against the exact Light Teal project archive prepared for this version.
It covers source compilation, unit tests, algorithm correctness checks, GUI event-loop
smoke tests, animation updates, and comparison-window behavior.

## Results

- ZIP archive integrity: passed.
- Python compilation (`python -m compileall -q .`): passed.
- Automated unit tests: **12/12 passed**.
- Backtracking: verified on 1x1, 2x2, 3x3, 4x4, 5x5, and 6x6 boards. It returns a valid
  complete tour on 1x1, 5x5, and 6x6 from the default top-left start; it correctly reports
  no tour on 2x2, 3x3, and 4x4.
- Genetic Algorithm and Memetic Algorithm: both returned valid complete 5x5 tours for
  10 out of 10 fixed seeds in an additional repeatability check (population 40,
  generation limit 120).
- GUI smoke test: passed under a virtual display. The app solved a 5x5 board, completed
  the replay animation, reached 25/25, and saved all three algorithms when Compare all
  was selected.
- Animation implementation: the knight's existing Canvas items are moved each frame;
  the entire board is redrawn only when a new square is reached, reducing per-frame work.
- Comparison window: opened successfully, including a mixed-board-size test; it now warns
  that execution times from different board sizes are not directly comparable.

## Improvements made during the audit

1. Added an odd-board checkerboard-colour precheck to Backtracking. For odd board sizes,
   a complete Hamiltonian path must start and end on the majority colour. An impossible
   minority-colour start is rejected immediately rather than exploring a huge search tree.
2. Added Genetic Algorithm probability validation for mutation and crossover rates.
3. Made the tour validator reject malformed paths safely instead of raising on unhashable
   or incorrectly typed coordinates.
4. Connected Backtracking's cancellation callback to recursive search.
5. Optimized animation frames to move persistent Canvas objects rather than reconstructing
   all board squares and path lines on every frame.
6. Added board-size labels and a warning for comparisons across different board sizes.
7. Expanded the automated tests from 6 to 12.

## Important limitations (not bugs)

- Backtracking is an exact search and can become very slow as board size increases. The
  GUI warns before running it on boards larger than 6x6.
- Genetic and Memetic Algorithms are stochastic heuristics. A partial result means the
  configured search did not find a full tour; it does not prove that no tour exists.
  Repeat stochastic runs and report success rates/averages for fair experiments.
- The GUI replays the final solution after the algorithm finishes. It does not visualize
  every internal search, crossover, mutation, or local-search operation.
- Solver execution time is measured separately from the GUI replay animation.
- The GUI smoke test ran in a virtual display in this environment. A final launch on the
  team's Windows machines is still recommended to confirm machine-specific font/rendering
  differences.

## Final assessment

The project passes the available automated and integration checks. The core Knight's Tour
validation and the three solver integrations work on the tested cases. This is a strong
verified build, but no finite test suite can prove that every stochastic run or every board
size will succeed. The limitations above should be stated accurately during the presentation.
