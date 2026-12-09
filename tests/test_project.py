import unittest
from core.board import KnightBoard
from core.utils import is_valid_tour, is_valid_move, get_valid_moves
from algorithms.backtracking import run_backtracking
from algorithms.genetic_algorithm import genetic_algorithm
from algorithms.memetic_algorithm import memetic_algorithm

class KnightTourTests(unittest.TestCase):
    def test_board_bookkeeping(self):
        b=KnightBoard(5)
        b.visit_square(0,0)
        self.assertTrue(b.is_visited(0,0))
        b.unvisit_square(0,0)
        self.assertFalse(b.is_visited(0,0))
        self.assertEqual(b.path,[])

    def test_move_rule(self):
        self.assertTrue(is_valid_move(0,0,2,1))
        self.assertFalse(is_valid_move(0,0,1,1))

    def test_backtracking_one_square(self):
        result=run_backtracking(1)
        self.assertTrue(result["success"])
        self.assertTrue(is_valid_tour(result["path"],1))

    def test_ga_one_square(self):
        result=genetic_algorithm(1)
        self.assertTrue(result["success"])
        self.assertTrue(is_valid_tour(result["path"],1))

    def test_ma_one_square(self):
        result=memetic_algorithm(1)
        self.assertTrue(result["success"])
        self.assertTrue(is_valid_tour(result["path"],1))

    def test_unsolvable_small_boards(self):
        for n in (2, 3, 4):
            self.assertFalse(run_backtracking(n)["success"])

    def test_odd_board_minority_colour_start_is_rejected_quickly(self):
        result = run_backtracking(5, start_row=0, start_col=1)
        self.assertFalse(result["success"])
        self.assertEqual(result["path"], [])
        self.assertEqual(result["iterations"], 0)

    def test_backtracking_finds_valid_five_by_five_tour(self):
        result = run_backtracking(5)
        self.assertTrue(result["success"])
        self.assertTrue(is_valid_tour(result["path"], 5))

    def test_ga_and_ma_find_valid_five_by_five_tours_with_fixed_seed(self):
        for solver in (genetic_algorithm, memetic_algorithm):
            result = solver(5, population_size=30, generations=80, seed=7)
            self.assertTrue(result["success"])
            self.assertTrue(is_valid_tour(result["path"], 5))

    def test_ga_rejects_invalid_rates(self):
        with self.assertRaises(ValueError):
            genetic_algorithm(5, mutation_rate=1.5)

    def test_validator_rejects_malformed_paths_without_crashing(self):
        self.assertFalse(is_valid_tour([[0, 0], [1, 1]], 1))
        self.assertFalse(is_valid_tour([(0, 0), (0, 0)], 2))

    def test_backtracking_honours_cancellation(self):
        result = run_backtracking(5, cancelled=lambda: True)
        self.assertTrue(result["cancelled"])
        self.assertEqual(result["path"], [])

if __name__=="__main__":
    unittest.main()
