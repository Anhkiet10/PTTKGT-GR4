"""
algorithms/dynamic_programming.py

Thuật toán Dynamic Programming (quy hoạch động) cho Knapsack 0/1.
Độ phức tạp O(n x capacity) — pseudo-polynomial. Luôn cho kết quả ĐÚNG,
nhưng khi capacity rất lớn (VD: dataset LARGE_CAPACITY), bảng DP phình to
gây chậm và tốn RAM dù n nhỏ.

Cài đặt dùng mảng 1 chiều (rolling array) để giảm bớt bộ nhớ từ O(n*W)
xuống O(W), nhưng thời gian chạy vẫn O(n*W).
"""

from __future__ import annotations

from typing import List, Tuple

from algorithms.base_algorithm import BaseKnapsackAlgorithm
from models.knapsack_instance import KnapsackInstance


class DynamicProgramming(BaseKnapsackAlgorithm):
    name = "DynamicProgramming"
    is_stochastic = False

    def _solve(self, instance: KnapsackInstance) -> Tuple[float, List[int], dict]:
        items = instance.items
        capacity = int(instance.capacity)

        # dp[w] = giá trị tối ưu đạt được với sức chứa w, sau khi xét các item
        # đã duyệt qua. Dùng "keep" để truy vết lựa chọn (traceback).
        dp = [0.0] * (capacity + 1)
        # keep[i][w] = True nếu item thứ i được chọn ở trạng thái capacity=w
        # Lưu dưới dạng list các bitset/list nhỏ để truy vết nghiệm.
        keep: List[bytearray] = [bytearray(capacity + 1) for _ in range(len(items))]

        for i, item in enumerate(items):
            w_i = int(item.weight)
            v_i = item.value
            if w_i > capacity:
                continue
            # Duyệt ngược để đảm bảo mỗi item chỉ được dùng tối đa 1 lần (0/1 knapsack)
            for w in range(capacity, w_i - 1, -1):
                candidate = dp[w - w_i] + v_i
                if candidate > dp[w]:
                    dp[w] = candidate
                    keep[i][w] = 1

        best_value = dp[capacity]

        # Truy vết nghiệm
        selected_indices: List[int] = []
        w = capacity
        for i in range(len(items) - 1, -1, -1):
            if keep[i][w]:
                selected_indices.append(items[i].index)
                w -= int(items[i].weight)

        return best_value, selected_indices, {"dp_table_cells": len(items) * (capacity + 1)}
