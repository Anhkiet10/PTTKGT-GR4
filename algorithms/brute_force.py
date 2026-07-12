"""
algorithms/brute_force.py

Thuật toán Brute Force (vét cạn): thử tất cả 2^n tổ hợp con của tập item.
Luôn cho kết quả ĐÚNG (nếu chạy xong) nhưng độ phức tạp O(2^n) khiến nó
timeout rất nhanh khi n lớn (n >= ~25-30).
"""

from __future__ import annotations

from itertools import combinations
from typing import List, Tuple

from algorithms.base_algorithm import BaseKnapsackAlgorithm
from models.knapsack_instance import KnapsackInstance


class BruteForce(BaseKnapsackAlgorithm):
    name = "BruteForce"
    is_stochastic = False

    def _solve(self, instance: KnapsackInstance) -> Tuple[float, List[int], dict]:
        items = instance.items
        n = len(items)
        capacity = instance.capacity

        best_value = 0.0
        best_combo: int = 0  # bit-mask của tổ hợp tốt nhất
        combos_checked = 0

        # Duyệt qua tất cả 2^n tập con bằng bit-mask để tối ưu tốc độ hằng số.
        for mask in range(1 << n):
            total_weight = 0.0
            total_value = 0.0
            for i in range(n):
                if mask & (1 << i):
                    total_weight += items[i].weight
                    total_value += items[i].value
            combos_checked += 1
            if total_weight <= capacity and total_value > best_value:
                best_value = total_value
                best_combo = mask

        selected_indices = [items[i].index for i in range(n) if best_combo & (1 << i)]
        return best_value, selected_indices, {"combos_checked": combos_checked}
