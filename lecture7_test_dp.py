import itertools
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from lecture7_dp_experiment import (
    climb_stairs, climb_stairs_table, coin_change, coin_change_greedy,
    coin_change_naive, edit_distance, edit_distance_naive, fib_const,
    fib_memo, fib_naive, fib_tab, grid_path, knapsack, knapsack_brute, lcs,
)


class TestFibonacci(unittest.TestCase):
    def test_table(self):
        self.assertEqual([fib_tab(i) for i in range(7)], [0, 1, 1, 2, 3, 5, 8])
        self.assertEqual(fib_tab(9), 34)

    def test_all_versions_agree(self):
        for n in range(0, 20):
            self.assertEqual(fib_naive(n), fib_memo(n))
            self.assertEqual(fib_naive(n), fib_tab(n))
            self.assertEqual(fib_naive(n), fib_const(n))

    def test_naive_call_counts(self):
        for n, expected in ((4, 9), (5, 15), (10, 177), (20, 21891)):
            counter = [0]
            fib_naive(n, counter)
            self.assertEqual(counter[0], expected)


class TestStairs(unittest.TestCase):
    def test_table(self):
        self.assertEqual(climb_stairs_table(6), [1, 2, 3, 5, 8, 13])

    def test_values(self):
        self.assertEqual(climb_stairs(3), 3)
        self.assertEqual(climb_stairs(5), 8)
        self.assertEqual(climb_stairs(7), 21)
        for n in range(1, 15):
            self.assertEqual(climb_stairs(n), climb_stairs_table(n)[-1])


class TestCoinChange(unittest.TestCase):
    def test_lecture_example(self):
        count, used = coin_change([1, 3, 4], 6)
        self.assertEqual((count, sorted(used)), (2, [3, 3]))
        self.assertEqual(coin_change_greedy([1, 3, 4], 6)[0], 3)

    def test_mcq(self):
        self.assertEqual(coin_change([1, 3, 4], 7)[0], 2)
        self.assertEqual(coin_change([1, 5, 6], 10)[0], 2)
        self.assertEqual(coin_change([1, 2, 5], 7)[0], 2)

    def test_dp_table_row(self):
        self.assertEqual([coin_change([1, 3, 4], a)[0] for a in range(7)], [0, 1, 2, 1, 1, 2, 2])

    def test_used_coins_add_up(self):
        for a in range(0, 40):
            count, used = coin_change([1, 3, 4], a)
            self.assertEqual(sum(used), a)
            self.assertEqual(len(used), count)

    def test_impossible(self):
        self.assertEqual(coin_change([2], 3), (None, []))

    def test_matches_naive(self):
        for a in range(0, 15):
            self.assertEqual(coin_change([1, 3, 4], a)[0], coin_change_naive([1, 3, 4], a))


class TestKnapsack(unittest.TestCase):
    def test_lecture_example(self):
        self.assertEqual(knapsack([2, 3, 4], [3, 4, 5], 5), (7, [0, 1]))  # A و B

    def test_mcq(self):
        self.assertEqual(knapsack([2, 3, 4], [3, 4, 6], 6)[0], 9)
        self.assertEqual(knapsack([3, 4, 2], [4, 5, 3], 7)[0], 9)

    def test_against_brute_force(self):
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randint(0, 8)
            w = [rng.randint(1, 8) for _ in range(n)]
            v = [rng.randint(1, 20) for _ in range(n)]
            cap = rng.randint(0, 20)
            best, chosen = knapsack(w, v, cap)
            self.assertEqual(best, knapsack_brute(w, v, cap))
            self.assertLessEqual(sum(w[i] for i in chosen), cap)
            self.assertEqual(sum(v[i] for i in chosen), best)


class TestGridPath(unittest.TestCase):
    def test_lecture_example(self):
        cost, path = grid_path([[1, 3, 1], [1, 5, 1], [4, 2, 1]])
        self.assertEqual(cost, 7)
        self.assertEqual(path[0], (0, 0))
        self.assertEqual(path[-1], (2, 2))

    def test_against_brute_force(self):
        rng = random.Random(2)
        for _ in range(50):
            rows, cols = rng.randint(1, 4), rng.randint(1, 4)
            grid = [[rng.randint(1, 9) for _ in range(cols)] for _ in range(rows)]
            best = float("inf")
            for downs in itertools.combinations(range(rows + cols - 2), rows - 1):
                r = c = 0
                total = grid[0][0]
                for step in range(rows + cols - 2):
                    r, c = (r + 1, c) if step in downs else (r, c + 1)
                    total += grid[r][c]
                best = min(best, total)
            self.assertEqual(grid_path(grid)[0], best)


class TestStrings(unittest.TestCase):
    def test_edit_distance(self):
        self.assertEqual(edit_distance("cat", "cut"), 1)
        self.assertEqual(edit_distance("kitten", "sitting"), 3)
        self.assertEqual(edit_distance("sun", "sat"), 2)
        self.assertEqual(edit_distance("", "abc"), 3)
        self.assertEqual(edit_distance("abc", ""), 3)
        self.assertEqual(edit_distance("same", "same"), 0)

    def test_edit_distance_matches_naive(self):
        rng = random.Random(3)
        for _ in range(100):
            a = "".join(rng.choices("abc", k=rng.randint(0, 6)))
            b = "".join(rng.choices("abc", k=rng.randint(0, 6)))
            self.assertEqual(edit_distance(a, b), edit_distance_naive(a, b))

    def test_lcs(self):
        self.assertEqual(lcs("ABCD", "ACD"), (3, "ACD"))
        self.assertEqual(lcs("AGCT", "GT"), (2, "GT"))
        self.assertEqual(lcs("abc", "xyz"), (0, ""))


if __name__ == "__main__":
    unittest.main()
