"""
algorithms/greedy.py

Thuật toán Greedy: sắp xếp item theo tỉ lệ value/weight giảm dần, chọn lần
lượt cho tới khi hết chỗ. Nhanh (O(n log n)) nhưng KHÔNG đảm bảo tối ưu cho
bài toán Knapsack 0/1 (chỉ tối ưu cho Fractional Knapsack).
"""

from __future__ import annotations

from typing import List, Tuple

from algorithms.base_algorithm import BaseKnapsackAlgorithm
from models.knapsack_instance import KnapsackInstance


class Greedy(BaseKnapsackAlgorithm):
    name = "Greedy"
    is_stochastic = False

    def _solve(self, instance: KnapsackInstance) -> Tuple[float, List[int], dict]:
        items_sorted = sorted(instance.items, key=lambda it: it.ratio, reverse=True)

        remaining_capacity = instance.capacity
        total_value = 0.0
        selected_indices: List[int] = []

        for item in items_sorted:
            if item.weight <= remaining_capacity:
                selected_indices.append(item.index)
                remaining_capacity -= item.weight
                total_value += item.value

        return total_value, selected_indices, {}
