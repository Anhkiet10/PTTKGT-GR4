"""
config.py

Cấu hình chung cho toàn bộ dự án: timeout, tham số GA, số lần lặp lại
để đo độ ổn định, đường dẫn thư mục, v.v.
"""

import os

# ----- Đường dẫn -----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "datasets", "data")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

# ----- Timeout (giây) cho mỗi lần chạy thuật toán -----
DEFAULT_TIMEOUT_SECONDS = 30

# Timeout riêng cho từng thuật toán trên từng dataset có thể override tại đây.
# Key: (algorithm_name, dataset_name) -> timeout (giây)
TIMEOUT_OVERRIDES = {
    ("BruteForce", "LARGE_N"): 20,
    ("BruteForce", "LARGE_CAPACITY"): 20,
    ("BruteForce", "MEDIUM"): 30,
    ("BruteForce", "HARD_BNB"): 20,
    ("BranchAndBound", "HARD_BNB"): 20,
    ("DynamicProgramming", "LARGE_CAPACITY"): 60,
}

# ----- Số lần lặp lại để đo độ ổn định (stability) -----
# Các thuật toán xác định (Brute Force, DP, Branch and Bound) chỉ cần chạy 1 lần
# vì luôn cho cùng 1 kết quả. Greedy cũng xác định.
# GA là ngẫu nhiên (stochastic) -> cần chạy nhiều lần với seed khác nhau.
NUM_RUNS_DETERMINISTIC = 1
NUM_RUNS_STOCHASTIC = 10

# ----- Tham số Genetic Algorithm -----
GA_POPULATION_SIZE = 100
GA_GENERATIONS = 200
GA_CROSSOVER_RATE = 0.8
GA_MUTATION_RATE = 0.02
GA_TOURNAMENT_SIZE = 3
GA_ELITISM_COUNT = 2

# ----- Seed mặc định cho reproducibility -----
BASE_RANDOM_SEED = 10
# ----- Danh sách dataset sẽ sinh & benchmark -----
DATASET_NAMES = [
    "SMALL",
    "MEDIUM",
    "LARGE_N",
    "LARGE_CAPACITY",
    "HARD_BNB",
]

# ----- Danh sách thuật toán sẽ benchmark (đúng thứ tự hiển thị) -----
ALGORITHM_NAMES = [
    "BruteForce",
    "Greedy",
    "DynamicProgramming",
    "BranchAndBound",
    "GeneticAlgorithm",
]
