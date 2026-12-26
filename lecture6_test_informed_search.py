import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lecture6_informed_search_experiment import (
    GOAL, GRAPH, H, H_STAR, LECTURE_START, astar_graph, greedy_graph,
    h_hamming_with_blank, h_manhattan, h_misplaced, h_zero, is_solvable,
    neighbors, scramble, solve,
)


class TestGraphExample(unittest.TestCase):
    def test_greedy_not_optimal(self):
        path, cost, popped = greedy_graph(GRAPH, H, "S", "G")
        self.assertEqual(path, ["S", "B", "D", "G"])
        self.assertEqual((cost, popped), (11, 4))

    def test_astar_optimal(self):
        path, cost, popped = astar_graph(GRAPH, H, "S", "G")
        self.assertEqual(path, ["S", "A", "C", "G"])
        self.assertEqual((cost, popped), (7, 5))

    def test_heuristic_is_admissible(self):
        self.assertTrue(all(H[n] <= H_STAR[n] for n in H))

    def test_overestimate_breaks_astar(self):
        # شريحة 39: لو h(C) = 10 بدل 3 بنخسر الطريق الأمثل
        _, cost, _ = astar_graph(GRAPH, dict(H, C=10), "S", "G")
        self.assertEqual(cost, 11)

    def test_h_zero_is_ucs(self):
        _, cost, _ = astar_graph(GRAPH, {n: 0 for n in H}, "S", "G")
        self.assertEqual(cost, 7)

    def test_practice_two(self):
        h = dict(H, D=0)
        self.assertEqual(astar_graph(GRAPH, h, "S", "G")[1], 7)
        self.assertEqual(greedy_graph(GRAPH, h, "S", "G")[1], 11)


class TestHeuristics(unittest.TestCase):
    def test_lecture_values(self):
        self.assertEqual(h_misplaced(LECTURE_START), 5)
        self.assertEqual(h_manhattan(LECTURE_START), 6)

    def test_practice_board(self):
        board = (1, 2, 3, 4, 6, 0, 7, 5, 8)
        self.assertEqual((h_misplaced(board), h_manhattan(board)), (3, 3))

    def test_goal_is_zero(self):
        for h in (h_misplaced, h_manhattan, h_hamming_with_blank):
            self.assertEqual(h(GOAL), 0)

    def test_hamming_with_blank_overestimates(self):
        one_move = (1, 2, 3, 4, 5, 6, 7, 0, 8)
        self.assertEqual(h_hamming_with_blank(one_move), 2)
        self.assertEqual(h_misplaced(one_move), 1)

    def test_neighbor_counts(self):
        self.assertEqual(len(list(neighbors((0, 1, 2, 3, 4, 5, 6, 7, 8)))), 2)  # ركن
        self.assertEqual(len(list(neighbors((1, 0, 2, 3, 4, 5, 6, 7, 8)))), 3)  # حرف
        self.assertEqual(len(list(neighbors((1, 2, 3, 4, 0, 5, 6, 7, 8)))), 4)  # منتصف


class TestPuzzleSearch(unittest.TestCase):
    def test_lecture_state(self):
        for h in (h_misplaced, h_manhattan, h_zero):
            path, _ = solve(LECTURE_START, h, "astar")
            self.assertEqual(len(path) - 1, 8)
        path, expanded = solve(LECTURE_START, h_misplaced, "astar")
        self.assertEqual(expanded, 16)
        _, expanded = solve(LECTURE_START, h_manhattan, "astar")
        self.assertEqual(expanded, 10)

    def test_paths_are_valid(self):
        rng = random.Random(1)
        for _ in range(10):
            start = scramble(12, rng)
            self.assertTrue(is_solvable(start))
            for h, mode in ((h_misplaced, "greedy"), (h_misplaced, "astar"), (h_manhattan, "astar")):
                path, _ = solve(start, h, mode)
                self.assertEqual(path[0], start)
                self.assertEqual(path[-1], GOAL)
                for a, b in zip(path, path[1:]):
                    self.assertIn(b, list(neighbors(a)))

    def test_astar_matches_ucs_and_beats_greedy(self):
        rng = random.Random(2)
        for _ in range(15):
            start = scramble(12, rng)
            best = len(solve(start, h_zero, "astar")[0])
            self.assertEqual(len(solve(start, h_misplaced, "astar")[0]), best)
            self.assertEqual(len(solve(start, h_manhattan, "astar")[0]), best)
            self.assertGreaterEqual(len(solve(start, h_misplaced, "greedy")[0]), best)

    def test_admissible_on_random_states(self):
        rng = random.Random(3)
        for _ in range(15):
            start = scramble(10, rng)
            true_cost = len(solve(start, h_manhattan, "astar")[0]) - 1
            self.assertLessEqual(h_misplaced(start), true_cost)
            self.assertLessEqual(h_manhattan(start), true_cost)

    def test_manhattan_dominates_misplaced(self):
        rng = random.Random(4)
        for _ in range(100):
            s = scramble(rng.randint(1, 30), rng)
            self.assertGreaterEqual(h_manhattan(s), h_misplaced(s))


if __name__ == "__main__":
    unittest.main()
