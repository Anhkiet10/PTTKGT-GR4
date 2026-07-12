"""
algorithms/branch_and_bound.py

Thuật toán Branch and Bound cho Knapsack 0/1, dùng chiến lược best-first
(hàng đợi ưu tiên theo upper bound) và bound tính bằng fractional knapsack
relaxation (LP relaxation).

Luôn cho kết quả ĐÚNG, và THƯỜNG nhanh hơn Brute Force nhờ cắt tỉa các
nhánh không thể tốt hơn nghiệm hiện tại. Tuy nhiên khi tỉ lệ value/weight
giữa các item gần như bằng nhau (dataset HARD_BNB), bound gần như không
phân biệt được nhánh tốt/xấu -> cắt tỉa rất kém -> B&B chậm gần bằng
Brute Force, dù độ phức tạp lý thuyết vẫn là O(2^n) trong trường hợp xấu
nhất.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import List, Tuple

from algorithms.base_algorithm import BaseKnapsackAlgorithm
from models.knapsack_instance import KnapsackInstance


@dataclass(order=True)
class _Node:
    # heapq là min-heap nên ta lưu -bound để lấy ra node có bound LỚN NHẤT trước
    neg_bound: float
    level: int = field(compare=False)
    value: float = field(compare=False)
    weight: float = field(compare=False)
    taken_mask: int = field(compare=False)


class BranchAndBound(BaseKnapsackAlgorithm):
    name = "BranchAndBound"
    is_stochastic = False

    def _solve(self, instance: KnapsackInstance) -> Tuple[float, List[int], dict]:
        # Sắp xếp item theo tỉ lệ value/weight giảm dần — cần thiết để tính
        # bound bằng fractional relaxation một cách chính xác.
        items = sorted(instance.items, key=lambda it: it.ratio, reverse=True)
        n = len(items)
        capacity = instance.capacity

        def bound(level: int, current_value: float, current_weight: float) -> float:
            """Upper bound = giá trị hiện tại + phần fractional có thể nhét thêm."""
            if current_weight >= capacity:
                return current_value
            total_value = current_value
            total_weight = current_weight
            for i in range(level, n):
                item = items[i]
                if total_weight + item.weight <= capacity:
                    total_weight += item.weight
                    total_value += item.value
                else:
                    remaining = capacity - total_weight
                    total_value += item.ratio * remaining
                    break
            return total_value

        best_value = 0.0
        best_mask = 0
        nodes_explored = 0

        root_bound = bound(0, 0.0, 0.0)
        heap: List[_Node] = [_Node(neg_bound=-root_bound, level=0, value=0.0, weight=0.0, taken_mask=0)]

        while heap:
            node = heapq.heappop(heap)
            nodes_explored += 1
            current_bound = -node.neg_bound

            # Cắt tỉa: nếu bound của node này không thể vượt qua nghiệm tốt nhất
            # hiện tại thì bỏ qua toàn bộ nhánh con của nó.
            if current_bound <= best_value:
                continue
            if node.level == n:
                continue

            item = items[node.level]

            # Nhánh 1: KHÔNG chọn item hiện tại
            b_without = bound(node.level + 1, node.value, node.weight)
            if b_without > best_value:
                heapq.heappush(
                    heap,
                    _Node(
                        neg_bound=-b_without,
                        level=node.level + 1,
                        value=node.value,
                        weight=node.weight,
                        taken_mask=node.taken_mask,
                    ),
                )

            # Nhánh 2: CÓ chọn item hiện tại (nếu còn đủ chỗ)
            new_weight = node.weight + item.weight
            if new_weight <= capacity:
                new_value = node.value + item.value
                if new_value > best_value:
                    best_value = new_value
                    best_mask = node.taken_mask | (1 << node.level)
                b_with = bound(node.level + 1, new_value, new_weight)
                if b_with > best_value:
                    heapq.heappush(
                        heap,
                        _Node(
                            neg_bound=-b_with,
                            level=node.level + 1,
                            value=new_value,
                            weight=new_weight,
                            taken_mask=node.taken_mask | (1 << node.level),
                        ),
                    )

        selected_indices = [items[i].index for i in range(n) if best_mask & (1 << i)]
        return best_value, selected_indices, {"nodes_explored": nodes_explored}
