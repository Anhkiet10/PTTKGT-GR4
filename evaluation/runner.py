"""
evaluation/runner.py

BenchmarkRunner: chạy toàn bộ (thuật toán x dataset), áp dụng timeout thực sự
(qua process con), lặp lại nhiều lần cho thuật toán ngẫu nhiên (GA) để đo
độ ổn định, và tính optimal_value tham chiếu (ground truth) bằng Dynamic
Programming khi có thể, để làm cơ sở tính "tỉ lệ đạt optimum".
"""

from __future__ import annotations

from typing import Dict, List, Optional

import config
from algorithms.base_algorithm import BaseKnapsackAlgorithm
from algorithms.brute_force import BruteForce
from algorithms.greedy import Greedy
from algorithms.dynamic_programming import DynamicProgramming
from algorithms.branch_and_bound import BranchAndBound
from algorithms.genetic_algorithm import GeneticAlgorithm
from evaluation.metrics import ComparisonMetrics, compute_metrics
from models.knapsack_instance import KnapsackInstance, KnapsackResult
from utils.logger import Logger
from utils.timer import run_with_timeout


class BenchmarkRunner:
    """Điều phối việc chạy benchmark cho 5 thuật toán trên nhiều dataset."""

    def __init__(
        self,
        timeout_seconds: float = config.DEFAULT_TIMEOUT_SECONDS,
        timeout_overrides: Optional[Dict[tuple, float]] = None,
    ):
        self.timeout_seconds = timeout_seconds
        self.timeout_overrides = timeout_overrides or config.TIMEOUT_OVERRIDES
        # optimal_value tham chiếu cho mỗi dataset, cache lại để không tính lại nhiều lần
        self._optimal_cache: Dict[str, Optional[float]] = {}

    # ------------------------------------------------------------------
    def _get_timeout(self, algorithm_name: str, dataset_name: str) -> float:
        return self.timeout_overrides.get((algorithm_name, dataset_name), self.timeout_seconds)

    def _make_deterministic_algorithms(self) -> List[BaseKnapsackAlgorithm]:
        return [BruteForce(), Greedy(), DynamicProgramming(), BranchAndBound()]

    def _get_or_compute_optimal(self, instance: KnapsackInstance) -> Optional[float]:
        """Trả về optimal_value tham chiếu cho dataset.

        Ưu tiên dùng optimal_value đã lưu sẵn trong instance. Nếu chưa có,
        thử tính bằng Dynamic Programming (không giới hạn thời gian quá chặt
        vì đây là bước chuẩn bị dữ liệu, không tính vào kết quả benchmark).
        """
        if instance.name in self._optimal_cache:
            return self._optimal_cache[instance.name]

        if instance.optimal_value is not None:
            self._optimal_cache[instance.name] = instance.optimal_value
            return instance.optimal_value

        Logger.info(f"Đang tính optimal_value tham chiếu cho dataset '{instance.name}' bằng DP...")
        dp_result = run_with_timeout(DynamicProgramming(), instance, timeout_seconds=120)
        optimal = dp_result.total_value if not dp_result.timed_out and dp_result.error is None else None
        self._optimal_cache[instance.name] = optimal
        instance.optimal_value = optimal
        return optimal

    # ------------------------------------------------------------------
    def run_algorithm_on_dataset(
        self, algorithm_factory, algorithm_name: str, instance: KnapsackInstance, num_runs: int, is_stochastic: bool
    ) -> List[KnapsackResult]:
        """Chạy 1 thuật toán trên 1 dataset `num_runs` lần, trả về danh sách kết quả."""
        timeout = self._get_timeout(algorithm_name, instance.name)
        results: List[KnapsackResult] = []

        for run_idx in range(num_runs):
            if is_stochastic:
                # Mỗi lần chạy dùng seed khác nhau để đo độ ổn định thực sự
                algorithm = algorithm_factory(seed=config.BASE_RANDOM_SEED + run_idx)
            else:
                algorithm = algorithm_factory()

            result = run_with_timeout(algorithm, instance, timeout_seconds=timeout)
            results.append(result)

            status = "TIMEOUT" if result.timed_out else ("ERROR" if result.error else "OK")
            Logger.info(
                f"  [{algorithm_name:20s}] run {run_idx + 1}/{num_runs} on {instance.name:16s} "
                f"-> {status:7s} value={result.total_value:>10.1f} "
                f"weight={result.total_weight:>10.1f}/{instance.capacity:<10.1f} "
                f"items={len(result.selected_indices):>3d} time={result.runtime_seconds:>8.4f}s"
            )

        return results

    def run_all(self, datasets: List[KnapsackInstance]) -> Dict[str, List[ComparisonMetrics]]:
        """Chạy toàn bộ 5 thuật toán trên toàn bộ dataset đưa vào.

        Returns:
            dict: dataset_name -> list ComparisonMetrics (1 phần tử / thuật toán)
        """
        all_metrics: Dict[str, List[ComparisonMetrics]] = {}

        for instance in datasets:
            Logger.section(f"DATASET: {instance.name}  (n={instance.n}, capacity={instance.capacity})")
            optimal_value = self._get_or_compute_optimal(instance)
            if optimal_value is not None:
                Logger.info(f"Optimal value tham chiếu: {optimal_value}")
            else:
                Logger.warning("Không thể xác định optimal_value tham chiếu (DP cũng timeout).")

            dataset_metrics: List[ComparisonMetrics] = []

            algorithm_specs = [
                ("BruteForce", lambda **kw: BruteForce(), config.NUM_RUNS_DETERMINISTIC, False),
                ("Greedy", lambda **kw: Greedy(), config.NUM_RUNS_DETERMINISTIC, False),
                ("DynamicProgramming", lambda **kw: DynamicProgramming(), config.NUM_RUNS_DETERMINISTIC, False),
                ("BranchAndBound", lambda **kw: BranchAndBound(), config.NUM_RUNS_DETERMINISTIC, False),
                ("GeneticAlgorithm", lambda **kw: GeneticAlgorithm(**kw), config.NUM_RUNS_STOCHASTIC, True),
            ]

            for algo_name, factory, num_runs, is_stochastic in algorithm_specs:
                results = self.run_algorithm_on_dataset(factory, algo_name, instance, num_runs, is_stochastic)
                metrics = compute_metrics(algo_name, instance.name, results, optimal_value=optimal_value)
                dataset_metrics.append(metrics)

            all_metrics[instance.name] = dataset_metrics

        return all_metrics
