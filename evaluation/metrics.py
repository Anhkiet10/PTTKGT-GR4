"""
evaluation/metrics.py

Tính toán 4 tiêu chí so sánh chính giữa các thuật toán:
    1. Giá trị nghiệm (solution value)      -> best_value, mean_value
    2. Thời gian chạy (runtime)             -> mean_runtime_seconds
    3. Tỉ lệ đạt optimum (optimality rate)  -> % số lần chạy đạt giá trị tối ưu
    4. Độ ổn định (stability)               -> độ lệch chuẩn giá trị giữa các lần chạy
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from typing import List, Optional

from models.knapsack_instance import KnapsackResult


@dataclass
class ComparisonMetrics:
    """Tổng hợp các chỉ số so sánh của MỘT thuật toán trên MỘT dataset,
    tính từ (có thể) nhiều lần chạy lặp lại."""

    algorithm_name: str
    dataset_name: str
    num_runs: int
    num_timeouts: int = 0
    num_errors: int = 0

    best_value: float = 0.0
    mean_value: float = 0.0

    mean_runtime_seconds: float = 0.0
    min_runtime_seconds: float = 0.0
    max_runtime_seconds: float = 0.0

    optimality_rate_percent: Optional[float] = None  # None nếu chưa biết optimal_value
    stability_std_value: float = 0.0          # độ lệch chuẩn của giá trị nghiệm
    stability_coefficient_variation: float = 0.0  # CV% = std/mean -> so sánh được giữa các thang giá trị khác nhau

    all_values: List[float] = field(default_factory=list)
    all_runtimes: List[float] = field(default_factory=list)

    # Kết quả (KnapsackResult) của lần chạy có giá trị TỐT NHẤT trong toàn bộ
    # num_runs lần — dùng để hiển thị chi tiết item/weight nào đã được chọn.
    best_result: Optional[KnapsackResult] = None

    def to_row(self) -> dict:
        """Xuất ra 1 dòng dữ liệu phẳng, tiện để ghi CSV / in bảng."""
        return {
            "algorithm": self.algorithm_name,
            "dataset": self.dataset_name,
            "num_runs": self.num_runs,
            "num_timeouts": self.num_timeouts,
            "num_errors": self.num_errors,
            "best_value": self.best_value,
            "mean_value": round(self.mean_value, 2),
            "mean_runtime_s": round(self.mean_runtime_seconds, 4),
            "min_runtime_s": round(self.min_runtime_seconds, 4),
            "max_runtime_s": round(self.max_runtime_seconds, 4),
            "optimality_rate_%": (
                round(self.optimality_rate_percent, 1)
                if self.optimality_rate_percent is not None
                else "N/A"
            ),
            "stability_std": round(self.stability_std_value, 2),
            "stability_cv_%": round(self.stability_coefficient_variation, 2),
        }


def compute_metrics(
    algorithm_name: str,
    dataset_name: str,
    results: List[KnapsackResult],
    optimal_value: Optional[float] = None,
    optimality_tolerance: float = 1e-6,
) -> ComparisonMetrics:
    """Tính toán ComparisonMetrics từ danh sách KnapsackResult (nhiều lần chạy).

    Args:
        results: danh sách kết quả (mỗi phần tử ứng với 1 lần chạy).
        optimal_value: giá trị tối ưu thực sự (nếu biết) để tính optimality_rate.
        optimality_tolerance: sai số cho phép khi so sánh giá trị == optimal
            (tránh lỗi số thực dấu phẩy động).
    """
    num_runs = len(results)
    successful = [r for r in results if not r.timed_out and r.error is None]
    num_timeouts = sum(1 for r in results if r.timed_out)
    num_errors = sum(1 for r in results if (r.error is not None and not r.timed_out))

    values = [r.total_value for r in successful if r.feasible]
    runtimes = [r.runtime_seconds for r in results]

    metrics = ComparisonMetrics(
        algorithm_name=algorithm_name,
        dataset_name=dataset_name,
        num_runs=num_runs,
        num_timeouts=num_timeouts,
        num_errors=num_errors,
        all_values=values,
        all_runtimes=runtimes,
    )

    if values:
        metrics.best_value = max(values)
        metrics.mean_value = statistics.mean(values)
        metrics.stability_std_value = statistics.pstdev(values) if len(values) > 1 else 0.0
        metrics.stability_coefficient_variation = (
            (metrics.stability_std_value / metrics.mean_value * 100) if metrics.mean_value else 0.0
        )

        if optimal_value is not None and optimal_value > 0:
            reached_optimal = sum(
                1 for v in values if abs(v - optimal_value) <= optimality_tolerance
            )
            metrics.optimality_rate_percent = reached_optimal / len(values) * 100

        # Lưu lại KnapsackResult của lần chạy tốt nhất (feasible, giá trị cao nhất)
        # để có thể hiển thị / xuất chi tiết item đã được chọn (weight, value).
        feasible_successful = [r for r in successful if r.feasible]
        if feasible_successful:
            metrics.best_result = max(feasible_successful, key=lambda r: r.total_value)

    if runtimes:
        metrics.mean_runtime_seconds = statistics.mean(runtimes)
        metrics.min_runtime_seconds = min(runtimes)
        metrics.max_runtime_seconds = max(runtimes)

    return metrics
