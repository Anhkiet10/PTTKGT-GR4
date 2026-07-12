"""
algorithms/base_algorithm.py

Lớp trừu tượng (abstract base class) mà mọi thuật toán Knapsack phải kế thừa.
Thiết kế theo mẫu Strategy Pattern: mỗi thuật toán là một "strategy" có cùng
interface `solve(instance) -> KnapsackResult`, cho phép Runner gọi thống nhất
mà không cần biết chi tiết cài đặt bên trong.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from typing import List, Tuple

from models.knapsack_instance import KnapsackInstance, KnapsackResult


class BaseKnapsackAlgorithm(ABC):
    """Interface chung cho tất cả thuật toán giải Knapsack 0/1."""

    #: Tên hiển thị của thuật toán (override ở subclass)
    name: str = "BaseAlgorithm"

    #: True nếu thuật toán có yếu tố ngẫu nhiên (ảnh hưởng tới cách đo độ ổn định)
    is_stochastic: bool = False

    def solve(self, instance: KnapsackInstance) -> KnapsackResult:
        """Giải bài toán và trả về KnapsackResult kèm thời gian chạy thực tế.

        Đây là template method: đo thời gian bao quanh việc gọi `_solve`,
        đồng thời bắt exception để không làm sập toàn bộ pipeline benchmark.
        """
        start = time.perf_counter()
        try:
            total_value, selected_indices, extra = self._solve(instance)
            elapsed = time.perf_counter() - start
            total_weight = sum(
                item.weight for item in instance.items if item.index in set(selected_indices)
            )
            return KnapsackResult(
                algorithm_name=self.name,
                dataset_name=instance.name,
                total_value=total_value,
                total_weight=total_weight,
                selected_indices=sorted(selected_indices),
                runtime_seconds=elapsed,
                feasible=total_weight <= instance.capacity,
                extra=extra,
            )
        except Exception as exc:  # noqa: BLE001 - muốn bắt mọi lỗi để benchmark không dừng
            elapsed = time.perf_counter() - start
            return KnapsackResult(
                algorithm_name=self.name,
                dataset_name=instance.name,
                runtime_seconds=elapsed,
                error=str(exc),
                feasible=False,
            )

    @abstractmethod
    def _solve(self, instance: KnapsackInstance) -> Tuple[float, List[int], dict]:
        """Cài đặt thực tế của thuật toán.

        Returns:
            total_value: tổng giá trị của nghiệm.
            selected_indices: danh sách index các item được chọn.
            extra: dict thông tin bổ sung (số node duyệt, số generation, ...).
        """
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"<{self.name}>"
