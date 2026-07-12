"""
models/item.py

Định nghĩa đối tượng Item (vật phẩm) dùng chung cho toàn bộ dự án.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    """Một vật phẩm trong bài toán Knapsack 0/1.

    Attributes:
        index: chỉ số của item trong danh sách gốc (dùng để tái tạo nghiệm).
        weight: trọng lượng của item.
        value: giá trị của item.
    """

    index: int
    weight: float
    value: float

    @property
    def ratio(self) -> float:
        """Tỉ lệ value/weight — dùng cho Greedy và bound của Branch and Bound."""
        return self.value / self.weight if self.weight > 0 else float("inf")

    def __repr__(self) -> str:
        return f"Item(#{self.index}, w={self.weight}, v={self.value})"
