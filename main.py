"""
main.py

Entry point của dự án. Chạy:
    python main.py                     -> benchmark toàn bộ 5 dataset
    python main.py --datasets SMALL MEDIUM   -> chỉ chạy 1 số dataset cụ thể
    python main.py --timeout 15        -> đổi timeout mặc định (giây)
"""

from __future__ import annotations

import argparse

import config
from evaluation.benchmark import Benchmark


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="So sánh Brute Force, Greedy, Dynamic Programming, "
        "Branch and Bound và Genetic Algorithm trên bài toán Knapsack 0/1."
    )
    parser.add_argument(
        "--datasets",
        nargs="+",
        default=config.DATASET_NAMES,
        choices=config.DATASET_NAMES,
        help="Danh sách dataset muốn chạy (mặc định: chạy toàn bộ 5 dataset).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=config.DEFAULT_TIMEOUT_SECONDS,
        help="Timeout mặc định (giây) cho mỗi lần chạy thuật toán.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    benchmark = Benchmark(dataset_names=args.datasets)
    benchmark.runner.timeout_seconds = args.timeout
    benchmark.run()


if __name__ == "__main__":
    main()
