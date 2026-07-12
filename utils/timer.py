"""
utils/timer.py

Tiện ích chạy một thuật toán với giới hạn thời gian (timeout) THỰC SỰ.

Lưu ý: các vòng lặp CPU-bound thuần Python (như Brute Force với n lớn)
không thể bị ngắt giữa chừng bằng threading.Timer hay signal trên mọi
nền tảng một cách an toàn. Cách đáng tin cậy nhất là chạy trong một
process con riêng biệt và kill process đó khi hết thời gian.
"""

from __future__ import annotations

import multiprocessing as mp
from typing import Any, Optional, Tuple

from algorithms.base_algorithm import BaseKnapsackAlgorithm
from models.knapsack_instance import KnapsackInstance, KnapsackResult


def _worker(algorithm: BaseKnapsackAlgorithm, instance: KnapsackInstance, queue: mp.Queue) -> None:
    """Hàm chạy trong process con: giải bài toán rồi đẩy kết quả vào Queue."""
    result = algorithm.solve(instance)
    queue.put(result)


def run_with_timeout(
    algorithm: BaseKnapsackAlgorithm,
    instance: KnapsackInstance,
    timeout_seconds: float,
) -> KnapsackResult:
    """Chạy `algorithm.solve(instance)` trong một process con, giới hạn thời gian.

    Nếu quá thời gian, process con bị terminate và trả về KnapsackResult
    với timed_out=True, feasible=False, total_value=0.
    """
    ctx = mp.get_context("spawn")
    queue: mp.Queue = ctx.Queue()
    process = ctx.Process(target=_worker, args=(algorithm, instance, queue))

    process.start()
    process.join(timeout=timeout_seconds)

    if process.is_alive():
        process.terminate()
        process.join()
        return KnapsackResult(
            algorithm_name=algorithm.name,
            dataset_name=instance.name,
            runtime_seconds=timeout_seconds,
            timed_out=True,
            feasible=False,
            error=f"Timeout sau {timeout_seconds}s",
        )

    if not queue.empty():
        return queue.get()

    # Process kết thúc nhưng không trả kết quả (crash bất thường)
    return KnapsackResult(
        algorithm_name=algorithm.name,
        dataset_name=instance.name,
        runtime_seconds=timeout_seconds,
        error="Process con kết thúc bất thường không rõ nguyên nhân",
        feasible=False,
    )
