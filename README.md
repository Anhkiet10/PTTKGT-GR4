# Knapsack Algorithm Comparison

So sánh 5 thuật toán giải bài toán **Knapsack 0/1**:

| Thuật toán | Loại | Đảm bảo tối ưu? |
|---|---|---|
| Brute Force | Vét cạn | Có |
| Greedy | Tham lam | Không |
| Dynamic Programming | Quy hoạch động | Có |
| Branch and Bound | Nhánh cận | Có |
| Genetic Algorithm | Metaheuristic | Không |

Trên **4 tiêu chí so sánh**:

1. **Giá trị nghiệm** (best/mean value)
2. **Thời gian chạy** (mean/min/max runtime)
3. **Tỉ lệ đạt optimum** (% số lần chạy đạt đúng giá trị tối ưu tham chiếu, tính bằng Dynamic Programming)
4. **Độ ổn định** (độ lệch chuẩn & hệ số biến thiên CV% của giá trị nghiệm qua nhiều lần chạy — quan trọng nhất với thuật toán ngẫu nhiên như GA)

## Cấu trúc thư mục

```
knapsack_comparison/
├── main.py                        # entry point, chạy: python main.py
├── config.py                      # timeout, tham số GA, danh sách dataset/thuật toán
├── requirements.txt
├── README.md
│
├── models/                        # domain models (OOP)
│   ├── item.py                    # class Item
│   └── knapsack_instance.py       # class KnapsackInstance, KnapsackResult
│
├── datasets/
│   ├── dataset_generator.py       # class DatasetGenerator — sinh 5 dataset
│   └── data/                      # dataset đã sinh, lưu dạng .json
│       ├── SMALL.json
│       ├── MEDIUM.json
│       ├── LARGE_N.json
│       ├── LARGE_CAPACITY.json
│       └── HARD_BNB.json
│
├── algorithms/                    # Strategy Pattern: mỗi thuật toán 1 class
│   ├── base_algorithm.py          # BaseKnapsackAlgorithm (abstract)
│   ├── brute_force.py
│   ├── greedy.py
│   ├── dynamic_programming.py
│   ├── branch_and_bound.py
│   └── genetic_algorithm.py
│
├── evaluation/
│   ├── metrics.py                 # class ComparisonMetrics + compute_metrics()
│   ├── runner.py                  # class BenchmarkRunner — chạy timeout + lặp lại
│   └── benchmark.py               # class Benchmark — pipeline cấp cao, xuất CSV
│
├── utils/
│   ├── timer.py                   # run_with_timeout() — timeout thật qua process con
│   └── logger.py                  # class Logger
│
├── results/
│   └── comparison_results.csv     # kết quả benchmark (sinh ra sau khi chạy)
│
└── tests/
    └── test_algorithms.py         # unittest kiểm tra tính đúng đắn
```

## Cách chạy

```bash
# Cài đặt (project chỉ dùng thư viện chuẩn, không bắt buộc cài gì thêm)
pip install -r requirements.txt   # chỉ cần nếu muốn vẽ biểu đồ từ CSV

# Chạy toàn bộ benchmark (5 dataset x 5 thuật toán)
python main.py

# Chỉ chạy 1 vài dataset cụ thể
python main.py --datasets SMALL MEDIUM

# Đổi timeout mặc định (giây) cho mỗi lần chạy
python main.py --timeout 15

# Chạy unit test
python -m unittest tests.test_algorithms -v
```

Kết quả benchmark được in ra console dưới dạng bảng, đồng thời xuất ra
`results/comparison_results.csv` để dễ dàng vẽ biểu đồ hoặc phân tích thêm
bằng pandas/matplotlib/Excel.

## 5 Dataset

| # | Tên | n | weight | value | capacity | Mục đích |
|---|---|---|---|---|---|---|
| 1 | SMALL | 10 | 1–20 | 1–50 | 50 | Sanity check — tất cả thuật toán chạy được |
| 2 | MEDIUM | 30 | 1–50 | 1–100 | 300 | Brute Force bắt đầu chậm rõ rệt |
| 3 | LARGE_N | 100 | 1–50 | 1–100 | 1000 | Brute Force **timeout**, các thuật toán khác vẫn OK |
| 4 | LARGE_CAPACITY | 100 | 1000–5000 | 1000–10000 | 1,000,000 | DP **chậm/ngốn RAM** dù n nhỏ (độ phức tạp DP phụ thuộc capacity, không phải n) |
| 5 | HARD_BNB | 22 | 10, 20, 30, ... | = 2×weight (tỉ lệ bằng nhau tuyệt đối) | ~50% tổng weight | Branch and Bound **cắt tỉa cực kém** (đã đo: ~6s / 2 triệu node so với DP chỉ ~0.003s) |

Đã thực nghiệm và xác nhận kết quả khớp đúng mục đích thiết kế:

```
Dataset          Algorithm               BestVal    MeanVal  MeanTime(s)  Optimal%
HARD_BNB         BruteForce               2520.0     2520.0      14.18       100.0
HARD_BNB         Greedy                   2400.0     2400.0       0.00         0.0   <- SAI (không đạt optimum)
HARD_BNB         DynamicProgramming       2520.0     2520.0       0.003      100.0
HARD_BNB         BranchAndBound           2520.0     2520.0       6.34       100.0   <- CHẬM BẤT THƯỜNG (đáng lẽ phải nhanh)
HARD_BNB         GeneticAlgorithm         2520.0     2520.0       0.26       100.0
```

## Thiết kế OOP

- **Strategy Pattern**: `BaseKnapsackAlgorithm` là abstract base class; mỗi
  thuật toán là một subclass cài đặt `_solve()`. `BenchmarkRunner` gọi
  thống nhất qua `algorithm.solve(instance)` mà không cần biết chi tiết
  bên trong — dễ dàng thêm thuật toán mới (VD: PSO, ACO, Tabu Search) chỉ
  bằng cách thêm 1 class mới kế thừa `BaseKnapsackAlgorithm`.
- **Template Method**: `BaseKnapsackAlgorithm.solve()` đo thời gian, bắt
  exception, và đóng gói kết quả thành `KnapsackResult` một cách nhất quán
  cho mọi thuật toán con.
- **Timeout thật qua process con** (`utils/timer.py`): vì các vòng lặp
  CPU-bound thuần Python (như Brute Force) không thể bị ngắt an toàn bằng
  threading/signal, dự án dùng `multiprocessing` để chạy mỗi lần giải
  trong 1 process riêng và `terminate()` khi hết thời gian.
- **Tách biệt Model – Algorithm – Evaluation**: `models/` chỉ chứa dữ liệu
  thuần (Item, KnapsackInstance, KnapsackResult), không lẫn logic thuật
  toán; `algorithms/` chỉ lo giải bài toán; `evaluation/` chỉ lo đo lường
  và tổng hợp — giúp dễ mở rộng, dễ test độc lập từng phần.

## Mở rộng thêm thuật toán khác (PSO, ACO, Tabu Search, SA...)

1. Tạo file mới trong `algorithms/`, kế thừa `BaseKnapsackAlgorithm`.
2. Cài đặt `_solve(self, instance) -> (total_value, selected_indices, extra_dict)`.
3. Đặt `is_stochastic = True` nếu thuật toán có yếu tố ngẫu nhiên (để
   `BenchmarkRunner` tự động chạy nhiều lần đo độ ổn định).
4. Đăng ký thuật toán trong `evaluation/runner.py` (danh sách `algorithm_specs`)
   và `config.ALGORITHM_NAMES`.
