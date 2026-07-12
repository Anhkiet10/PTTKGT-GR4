"""
models/knapsack_instance.py

Đối tượng đại diện cho một bài toán Knapsack cụ thể (một dataset instance)
và đối tượng đại diện cho kết quả trả về của một thuật toán.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import List, Optional

from models.item import Item


@dataclass
class KnapsackInstance:
    """Một instance bài toán Knapsack 0/1.

    Attributes:
        name: tên dataset (VD: "SMALL", "MEDIUM", ...).
        items: danh sách các Item.
        capacity: sức chứa của balo.
        optimal_value: giá trị tối ưu đã biết trước (nếu có, dùng để tính
            tỉ lệ đạt optimum). None nếu chưa biết / không thể tính được.
    """

    name: str
    items: List[Item]
    capacity: float
    optimal_value: Optional[float] = None

    @property
    def n(self) -> int:
        return len(self.items)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "capacity": self.capacity,
            "optimal_value": self.optimal_value,
            "items": [
                {"index": it.index, "weight": it.weight, "value": it.value}
                for it in self.items
            ],
        }

    @staticmethod
    def from_dict(data: dict) -> "KnapsackInstance":
        items = [
            Item(index=d["index"], weight=d["weight"], value=d["value"])
            for d in data["items"]
        ]
        return KnapsackInstance(
            name=data["name"],
            items=items,
            capacity=data["capacity"],
            optimal_value=data.get("optimal_value"),
        )

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @staticmethod
    def load(path: str) -> "KnapsackInstance":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return KnapsackInstance.from_dict(data)

    def __repr__(self) -> str:
        return f"KnapsackInstance(name={self.name}, n={self.n}, capacity={self.capacity})"


@dataclass
class KnapsackResult:
    """Kết quả trả về sau khi một thuật toán giải một KnapsackInstance.

    Attributes:
        algorithm_name: tên thuật toán.
        dataset_name: tên dataset đã giải.
        total_value: tổng giá trị của nghiệm tìm được.
        total_weight: tổng trọng lượng của nghiệm tìm được.
        selected_indices: danh sách index các item được chọn.
        runtime_seconds: thời gian chạy thực tế (giây).
        timed_out: True nếu thuật toán bị dừng do vượt quá thời gian cho phép.
        error: thông báo lỗi nếu có exception xảy ra trong lúc chạy.
        feasible: True nếu tổng trọng lượng <= capacity (nghiệm hợp lệ).
        extra: thông tin bổ sung tuỳ thuật toán (VD: số node duyệt của B&B,
            số generation của GA, ...).
    """

    algorithm_name: str
    dataset_name: str
    total_value: float = 0.0
    total_weight: float = 0.0
    selected_indices: List[int] = field(default_factory=list)
    runtime_seconds: float = 0.0
    timed_out: bool = False
    error: Optional[str] = None
    feasible: bool = True
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "algorithm_name": self.algorithm_name,
            "dataset_name": self.dataset_name,
            "total_value": self.total_value,
            "total_weight": self.total_weight,
            "selected_indices": self.selected_indices,
            "runtime_seconds": self.runtime_seconds,
            "timed_out": self.timed_out,
            "error": self.error,
            "feasible": self.feasible,
            "extra": self.extra,
        }
