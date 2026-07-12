"""
datasets/dataset_generator.py

Sinh 5 dataset dùng để so sánh 5 thuật toán Knapsack:

    1. SMALL           -> tất cả thuật toán chạy được, dùng làm sanity check.
    2. MEDIUM          -> Brute Force bắt đầu chậm rõ rệt.
    3. LARGE_N         -> Brute Force chắc chắn timeout, các thuật toán khác vẫn ổn.
    4. LARGE_CAPACITY  -> DP gặp khó khăn (bảng DP quá lớn / ngốn RAM) dù n nhỏ.
    5. HARD_BNB        -> tỉ lệ value/weight gần như bằng nhau -> Branch and Bound
                          cắt tỉa rất kém, suy biến gần như Brute Force.

Mỗi dataset được lưu dưới dạng JSON trong datasets/data/<name>.json
thông qua KnapsackInstance.save().
"""

from __future__ import annotations

import os
import random
from typing import List, Optional

from models.item import Item
from models.knapsack_instance import KnapsackInstance
import config


class DatasetGenerator:
    """Sinh và quản lý các bộ dataset chuẩn cho bài toán Knapsack."""

    def __init__(self, seed: int = config.BASE_RANDOM_SEED, data_dir: str = config.DATA_DIR):
        self.seed = seed
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    # ------------------------------------------------------------------
    # Các dataset cụ thể
    # ------------------------------------------------------------------
    def generate_small(self) -> KnapsackInstance:
        """Dataset 1: SMALL — n=10, weight 1-20, value 1-50, capacity=50."""
        rng = random.Random(self.seed)
        items = self._random_items(rng, n=10, w_range=(1, 20), v_range=(1, 50))
        return KnapsackInstance(name="SMALL", items=items, capacity=50)

    def generate_medium(self) -> KnapsackInstance:
        """Dataset 2: MEDIUM — n=30, weight 1-50, value 1-100, capacity=300."""
        rng = random.Random(self.seed + 1)
        items = self._random_items(rng, n=30, w_range=(1, 50), v_range=(1, 100))
        return KnapsackInstance(name="MEDIUM", items=items, capacity=300)

    def generate_large_n(self) -> KnapsackInstance:
        """Dataset 3: LARGE_N — n=100, weight 1-50, value 1-100, capacity=1000."""
        rng = random.Random(self.seed + 2)
        items = self._random_items(rng, n=100, w_range=(1, 50), v_range=(1, 100))
        return KnapsackInstance(name="LARGE_N", items=items, capacity=1000)

    def generate_large_capacity(self) -> KnapsackInstance:
        """Dataset 4: LARGE_CAPACITY — n=100, weight 1000-5000,
        value 1000-10000, capacity=1_000_000.

        n nhỏ nhưng capacity cực lớn -> bảng DP (n x capacity) phình to,
        minh hoạ độ phức tạp DP phụ thuộc vào capacity chứ không phải n.
        """
        rng = random.Random(self.seed + 3)
        items = self._random_items(rng, n=100, w_range=(1000, 5000), v_range=(1000, 10000))
        return KnapsackInstance(name="LARGE_CAPACITY", items=items, capacity=1_000_000)

    def generate_hard_bnb(
        self,
        n: int = 22,
        base_weight: int = 10,
        weight_step: int = 10,
        ratio: float = 2.0,
        noise: float = 0.0,
    ) -> KnapsackInstance:
        """Dataset 5: HARD_BNB — các item có tỉ lệ value/weight bằng NHAU TUYỆT ĐỐI
        (noise=0.0 mặc định).

        Sinh các item dạng: weight = base_weight + i*weight_step,
        value = ratio * weight (chính xác, không nhiễu) để tỉ lệ value/weight
        đồng nhất tuyệt đối giữa các item -> bound của Branch and Bound
        (fractional relaxation) hoàn toàn KHÔNG phân biệt được nhánh tốt/xấu
        (mọi tập con cùng tổng trọng lượng đều có cùng bound) -> bài toán suy
        biến gần giống Subset-Sum, khiến B&B phải duyệt gần như toàn bộ cây
        tìm kiếm.

        Đã thực nghiệm: với n=22 (mặc định), Branch and Bound mất ~5-6 giây
        và duyệt hơn 2 triệu node, trong khi Dynamic Programming trên CÙNG
        dataset chỉ mất ~0.003 giây — một minh chứng rất rõ ràng rằng
        "Branch and Bound không phải lúc nào cũng nhanh hơn DP/Brute Force",
        dù B&B vẫn luôn cho kết quả ĐÚNG. n=22 cũng đủ nhỏ để Brute Force
        (2^22 ~ 4.2 triệu tổ hợp) vẫn chạy xong trong vài giây, dùng làm
        baseline đối chứng.

        Lưu ý: nếu đặt noise > 0, tỉ lệ giữa các item sẽ hơi lệch nhau,
        giúp bound phân biệt được phần nào -> B&B cắt tỉa tốt hơn hẳn (nhanh
        trở lại). Điều này cũng minh hoạ thêm rằng độ khó của B&B rất NHẠY
        CẢM với cấu trúc dữ liệu đầu vào, không chỉ phụ thuộc n hay capacity.
        """
        rng = random.Random(self.seed + 4)
        items: List[Item] = []
        total_weight = 0
        for i in range(n):
            weight = base_weight + i * weight_step
            # value gần đúng bằng ratio * weight, cộng nhiễu nhỏ ngẫu nhiên
            # để tránh trùng lặp tuyệt đối (vẫn giữ tỉ lệ gần như nhau).
            value = round(weight * ratio * (1 + rng.uniform(-noise, noise)))
            items.append(Item(index=i, weight=weight, value=value))
            total_weight += weight

        # Capacity ~ 50% tổng trọng lượng để bài toán "vừa sức chọn lọc"
        capacity = int(total_weight * 0.5)
        return KnapsackInstance(name="HARD_BNB", items=items, capacity=capacity)

    # ------------------------------------------------------------------
    # Tiện ích
    # ------------------------------------------------------------------
    @staticmethod
    def _random_items(rng: random.Random, n: int, w_range: tuple, v_range: tuple) -> List[Item]:
        items = []
        for i in range(n):
            w = rng.randint(*w_range)
            v = rng.randint(*v_range)
            items.append(Item(index=i, weight=w, value=v))
        return items

    def generate_all(self) -> List[KnapsackInstance]:
        """Sinh toàn bộ 5 dataset."""
        return [
            self.generate_small(),
            self.generate_medium(),
            self.generate_large_n(),
            self.generate_large_capacity(),
            self.generate_hard_bnb(),
        ]

    def generate_and_save_all(self) -> List[str]:
        """Sinh toàn bộ dataset và lưu ra file JSON. Trả về danh sách đường dẫn."""
        paths = []
        for instance in self.generate_all():
            path = os.path.join(self.data_dir, f"{instance.name}.json")
            instance.save(path)
            paths.append(path)
        return paths

    def load_or_generate(self, name: str) -> KnapsackInstance:
        """Load dataset từ file nếu đã tồn tại, ngược lại sinh mới và lưu lại."""
        path = os.path.join(self.data_dir, f"{name}.json")
        if os.path.exists(path):
            return KnapsackInstance.load(path)

        generator_map = {
            "SMALL": self.generate_small,
            "MEDIUM": self.generate_medium,
            "LARGE_N": self.generate_large_n,
            "LARGE_CAPACITY": self.generate_large_capacity,
            "HARD_BNB": self.generate_hard_bnb,
        }
        if name not in generator_map:
            raise ValueError(f"Unknown dataset name: {name}")

        instance = generator_map[name]()
        instance.save(path)
        return instance


if __name__ == "__main__":
    gen = DatasetGenerator()
    paths = gen.generate_and_save_all()
    for p in paths:
        print(f"Generated: {p}")
