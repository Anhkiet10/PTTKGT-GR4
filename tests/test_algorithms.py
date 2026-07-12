"""
tests/test_algorithms.py

Unit test đơn giản (dùng unittest chuẩn, không cần pytest) để kiểm tra:
    - Các thuật toán CHÍNH XÁC (Brute Force, DP, Branch and Bound) phải
      cho ra CÙNG một giá trị tối ưu trên các instance nhỏ.
    - Greedy có thể cho giá trị <= giá trị tối ưu (không nhất thiết bằng).
    - GA cho giá trị <= giá trị tối ưu, và >= 0.

Chạy: python -m unittest tests.test_algorithms -v
"""

from __future__ import annotations

import unittest

from algorithms.brute_force import BruteForce
from algorithms.greedy import Greedy
from algorithms.dynamic_programming import DynamicProgramming
from algorithms.branch_and_bound import BranchAndBound
from algorithms.genetic_algorithm import GeneticAlgorithm
from models.item import Item
from models.knapsack_instance import KnapsackInstance


class TestExactAlgorithmsAgree(unittest.TestCase):
    """Kiểm tra Brute Force, DP, Branch and Bound cho cùng kết quả tối ưu."""

    def setUp(self) -> None:
        # Instance kinh điển: optimal = 220 (chọn item value=100,w=20 và value=120,w=30)
        self.items = [
            Item(index=0, weight=10, value=60),
            Item(index=1, weight=20, value=100),
            Item(index=2, weight=30, value=120),
        ]
        self.instance = KnapsackInstance(name="TEST_CLASSIC", items=self.items, capacity=50)
        self.expected_optimal = 220.0

    def test_brute_force_correct(self):
        result = BruteForce().solve(self.instance)
        self.assertEqual(result.total_value, self.expected_optimal)
        self.assertTrue(result.feasible)

    def test_dynamic_programming_correct(self):
        result = DynamicProgramming().solve(self.instance)
        self.assertEqual(result.total_value, self.expected_optimal)
        self.assertTrue(result.feasible)

    def test_branch_and_bound_correct(self):
        result = BranchAndBound().solve(self.instance)
        self.assertEqual(result.total_value, self.expected_optimal)
        self.assertTrue(result.feasible)

    def test_all_exact_algorithms_agree_on_random_small_instance(self):
        items = [
            Item(index=0, weight=2, value=3),
            Item(index=1, weight=3, value=4),
            Item(index=2, weight=4, value=5),
            Item(index=3, weight=5, value=6),
            Item(index=4, weight=9, value=10),
        ]
        instance = KnapsackInstance(name="TEST_RANDOM_SMALL", items=items, capacity=10)

        bf = BruteForce().solve(instance).total_value
        dp = DynamicProgramming().solve(instance).total_value
        bnb = BranchAndBound().solve(instance).total_value

        self.assertEqual(bf, dp)
        self.assertEqual(dp, bnb)


class TestApproximateAlgorithms(unittest.TestCase):
    """Kiểm tra Greedy và GA cho nghiệm hợp lệ và không vượt quá optimal."""

    def setUp(self) -> None:
        self.items = [
            Item(index=0, weight=10, value=60),
            Item(index=1, weight=20, value=100),
            Item(index=2, weight=30, value=120),
        ]
        self.instance = KnapsackInstance(name="TEST_CLASSIC", items=self.items, capacity=50)
        self.optimal = 220.0

    def test_greedy_feasible_and_not_better_than_optimal(self):
        result = Greedy().solve(self.instance)
        self.assertTrue(result.feasible)
        self.assertLessEqual(result.total_value, self.optimal)

    def test_ga_feasible_and_not_better_than_optimal(self):
        result = GeneticAlgorithm(
            population_size=30, generations=50, seed=1
        ).solve(self.instance)
        self.assertTrue(result.feasible)
        self.assertLessEqual(result.total_value, self.optimal + 1e-6)
        self.assertGreaterEqual(result.total_value, 0)


class TestEdgeCases(unittest.TestCase):
    def test_empty_items(self):
        instance = KnapsackInstance(name="EMPTY", items=[], capacity=10)
        for algo in [BruteForce(), Greedy(), DynamicProgramming(), BranchAndBound()]:
            result = algo.solve(instance)
            self.assertEqual(result.total_value, 0)

    def test_zero_capacity(self):
        items = [Item(index=0, weight=5, value=10)]
        instance = KnapsackInstance(name="ZERO_CAP", items=items, capacity=0)
        for algo in [BruteForce(), Greedy(), DynamicProgramming(), BranchAndBound()]:
            result = algo.solve(instance)
            self.assertEqual(result.total_value, 0)


if __name__ == "__main__":
    unittest.main()
