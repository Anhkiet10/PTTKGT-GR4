"""
evaluation/benchmark.py

Điểm điều phối cấp cao nhất cho việc benchmark: sinh/dataset load, chạy
BenchmarkRunner, rồi xuất kết quả ra CSV + in bảng so sánh ra console,
đồng thời hiển thị/xuất chi tiết CÁC ITEM (weight, value) đã được chọn
trong nghiệm tốt nhất của từng thuật toán trên từng dataset.
"""

from __future__ import annotations

import csv
import json
import os
from typing import Dict, List

import config
from datasets.dataset_generator import DatasetGenerator
from evaluation.metrics import ComparisonMetrics
from evaluation.runner import BenchmarkRunner
from models.knapsack_instance import KnapsackInstance
from utils.logger import Logger


class Benchmark:
    """Lớp cấp cao dùng để chạy toàn bộ pipeline so sánh 5 thuật toán."""

    def __init__(
        self,
        dataset_names: List[str] = None,
        results_dir: str = config.RESULTS_DIR,
        max_items_to_print: int = 20,
    ):
        self.dataset_names = dataset_names or config.DATASET_NAMES
        self.results_dir = results_dir
        self.max_items_to_print = max_items_to_print
        os.makedirs(self.results_dir, exist_ok=True)
        self.generator = DatasetGenerator()
        self.runner = BenchmarkRunner()

    def run(self) -> Dict[str, List[ComparisonMetrics]]:
        Logger.section("SINH / LOAD DATASETS")
        datasets = [self.generator.load_or_generate(name) for name in self.dataset_names]
        for d in datasets:
            Logger.info(f"{d}")

        # Lưu lại theo tên để tra cứu Item (weight/value) khi in chi tiết nghiệm.
        datasets_by_name = {d.name: d for d in datasets}

        all_metrics = self.runner.run_all(datasets)

        self._export_csv(all_metrics)
        self._print_summary(all_metrics)
        self._print_selected_items(all_metrics, datasets_by_name)
        self._export_selected_items_json(all_metrics, datasets_by_name)

        return all_metrics

    # ------------------------------------------------------------------
    def _export_csv(self, all_metrics: Dict[str, List[ComparisonMetrics]]) -> None:
        path = os.path.join(self.results_dir, "comparison_results.csv")
        rows = []
        for dataset_name, metrics_list in all_metrics.items():
            for m in metrics_list:
                rows.append(m.to_row())

        if not rows:
            return

        fieldnames = list(rows[0].keys())
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

        Logger.info(f"Đã xuất kết quả CSV: {path}")

    def _print_summary(self, all_metrics: Dict[str, List[ComparisonMetrics]]) -> None:
        Logger.section("BẢNG TỔNG HỢP SO SÁNH")

        header = (
            f"{'Dataset':16s} {'Algorithm':20s} {'BestVal':>10s} {'MeanVal':>10s} "
            f"{'MeanTime(s)':>12s} {'Optimal%':>9s} {'StabilityCV%':>13s} {'Timeouts':>9s}"
        )
        print(header)
        print("-" * len(header))

        for dataset_name, metrics_list in all_metrics.items():
            for m in metrics_list:
                optimal_str = (
                    f"{m.optimality_rate_percent:8.1f}"
                    if m.optimality_rate_percent is not None
                    else f"{'N/A':>8s}"
                )
                print(
                    f"{dataset_name:16s} {m.algorithm_name:20s} {m.best_value:>10.1f} {m.mean_value:>10.1f} "
                    f"{m.mean_runtime_seconds:>12.4f} {optimal_str:>9s} "
                    f"{m.stability_coefficient_variation:>13.2f} {m.num_timeouts:>9d}"
                )
            print("-" * len(header))

    # ------------------------------------------------------------------
    def _print_selected_items(
        self,
        all_metrics: Dict[str, List[ComparisonMetrics]],
        datasets_by_name: Dict[str, KnapsackInstance],
    ) -> None:
        """In ra danh sách item (index, weight, value) đã được chọn trong
        nghiệm TỐT NHẤT của mỗi thuật toán trên mỗi dataset.

        Nếu số item được chọn quá nhiều (> max_items_to_print), chỉ in
        tóm tắt (số lượng + tổng weight/value) để tránh làm rối console;
        danh sách đầy đủ luôn được ghi ra file JSON (xem _export_selected_items_json).
        """
        Logger.section("CHI TIẾT ITEM ĐƯỢC CHỌN (nghiệm tốt nhất mỗi thuật toán)")

        for dataset_name, metrics_list in all_metrics.items():
            instance = datasets_by_name.get(dataset_name)
            items_by_index = {it.index: it for it in instance.items} if instance else {}

            print(f"\n--- Dataset: {dataset_name} (capacity = {instance.capacity if instance else '?'}) ---")

            for m in metrics_list:
                if m.best_result is None:
                    print(f"  [{m.algorithm_name:20s}] Không có nghiệm hợp lệ (timeout/error).")
                    continue

                r = m.best_result
                utilization = (r.total_weight / instance.capacity * 100) if instance and instance.capacity else 0.0
                print(
                    f"  [{m.algorithm_name:20s}] value={r.total_value:.1f}  "
                    f"weight={r.total_weight:.1f}/{instance.capacity if instance else '?'} "
                    f"({utilization:.1f}% capacity)  so_items_chon={len(r.selected_indices)}"
                )

                if len(r.selected_indices) <= self.max_items_to_print:
                    detail_parts = []
                    for idx in r.selected_indices:
                        item = items_by_index.get(idx)
                        if item is not None:
                            detail_parts.append(f"#{idx}(w={item.weight:g},v={item.value:g})")
                        else:
                            detail_parts.append(f"#{idx}")
                    print(f"      Items: {', '.join(detail_parts)}")
                else:
                    weights = [items_by_index[idx].weight for idx in r.selected_indices if idx in items_by_index]
                    print(
                        f"      (Danh sách quá dài, chỉ hiện tóm tắt — "
                        f"xem đầy đủ trong results/selected_items.json) "
                        f"min_w={min(weights):g} max_w={max(weights):g}"
                    )

    def _export_selected_items_json(
        self,
        all_metrics: Dict[str, List[ComparisonMetrics]],
        datasets_by_name: Dict[str, KnapsackInstance],
    ) -> None:
        """Xuất TOÀN BỘ chi tiết item được chọn (index, weight, value) của
        nghiệm tốt nhất mỗi thuật toán/dataset ra 1 file JSON duy nhất,
        để dễ kiểm tra lại hoặc xử lý tiếp bằng script khác."""
        path = os.path.join(self.results_dir, "selected_items.json")
        output: Dict[str, Dict[str, dict]] = {}

        for dataset_name, metrics_list in all_metrics.items():
            instance = datasets_by_name.get(dataset_name)
            items_by_index = {it.index: it for it in instance.items} if instance else {}
            output[dataset_name] = {}

            for m in metrics_list:
                if m.best_result is None:
                    output[dataset_name][m.algorithm_name] = {
                        "status": "no_feasible_result",
                    }
                    continue

                r = m.best_result
                selected_items = [
                    {
                        "index": idx,
                        "weight": items_by_index[idx].weight,
                        "value": items_by_index[idx].value,
                    }
                    for idx in r.selected_indices
                    if idx in items_by_index
                ]
                output[dataset_name][m.algorithm_name] = {
                    "total_value": r.total_value,
                    "total_weight": r.total_weight,
                    "capacity": instance.capacity if instance else None,
                    "num_items_selected": len(r.selected_indices),
                    "selected_items": selected_items,
                }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)

        Logger.info(f"Đã xuất chi tiết item được chọn: {path}")


if __name__ == "__main__":
    benchmark = Benchmark()
    benchmark.run()
