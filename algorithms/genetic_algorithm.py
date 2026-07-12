"""
algorithms/genetic_algorithm.py

Genetic Algorithm (GA) cho Knapsack 0/1. Biểu diễn nhiễm sắc thể (chromosome)
là một chuỗi bit độ dài n (1 = chọn item, 0 = không chọn). Đây là thuật toán
metaheuristic NGẪU NHIÊN (stochastic): không đảm bảo tìm được nghiệm tối ưu,
kết quả có thể khác nhau giữa các lần chạy -> cần chạy nhiều lần với seed
khác nhau để đánh giá "tỉ lệ đạt optimum" và "độ ổn định".

Các bước chính:
    1. Khởi tạo quần thể ngẫu nhiên.
    2. Đánh giá fitness (phạt nặng nếu vượt capacity - "penalty method").
    3. Chọn lọc bằng Tournament Selection.
    4. Lai ghép (crossover) 1 điểm.
    5. Đột biến (mutation) lật bit ngẫu nhiên.
    6. Elitism: giữ lại k cá thể tốt nhất qua mỗi thế hệ.
"""

from __future__ import annotations

import random
from typing import List, Tuple

from algorithms.base_algorithm import BaseKnapsackAlgorithm
from models.knapsack_instance import KnapsackInstance
import config


class GeneticAlgorithm(BaseKnapsackAlgorithm):
    name = "GeneticAlgorithm"
    is_stochastic = True

    def __init__(
        self,
        population_size: int = config.GA_POPULATION_SIZE,
        generations: int = config.GA_GENERATIONS,
        crossover_rate: float = config.GA_CROSSOVER_RATE,
        mutation_rate: float = config.GA_MUTATION_RATE,
        tournament_size: int = config.GA_TOURNAMENT_SIZE,
        elitism_count: int = config.GA_ELITISM_COUNT,
        seed: int | None = None,
    ):
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.tournament_size = tournament_size
        self.elitism_count = elitism_count
        self.seed = seed

    def _solve(self, instance: KnapsackInstance) -> Tuple[float, List[int], dict]:
        rng = random.Random(self.seed)
        items = instance.items
        n = len(items)
        capacity = instance.capacity
        weights = [it.weight for it in items]
        values = [it.value for it in items]

        def fitness(chromosome: List[int]) -> float:
            total_w = sum(w for w, bit in zip(weights, chromosome) if bit)
            total_v = sum(v for v, bit in zip(values, chromosome) if bit)
            if total_w <= capacity:
                return total_v
            # Phạt tuyến tính theo phần vượt capacity để hướng cá thể về vùng hợp lệ
            overload = total_w - capacity
            penalty = overload * (max(values) / max(weights) if weights else 1)
            return total_v - penalty * 2

        def repair(chromosome: List[int]) -> List[int]:
            """Sửa nghiệm không hợp lệ bằng cách loại bỏ item có ratio thấp nhất
            cho tới khi thỏa capacity — giúp quần thể hội tụ nhanh hơn."""
            total_w = sum(w for w, bit in zip(weights, chromosome) if bit)
            if total_w <= capacity:
                return chromosome
            order = sorted(
                (i for i in range(n) if chromosome[i] == 1),
                key=lambda i: items[i].ratio,
            )
            chromosome = list(chromosome)
            idx = 0
            while total_w > capacity and idx < len(order):
                i = order[idx]
                chromosome[i] = 0
                total_w -= weights[i]
                idx += 1
            return chromosome

        def random_chromosome() -> List[int]:
            return [1 if rng.random() < 0.3 else 0 for _ in range(n)]

        def tournament_select(population: List[List[int]], fits: List[float]) -> List[int]:
            contenders = rng.sample(range(len(population)), k=min(self.tournament_size, len(population)))
            best_idx = max(contenders, key=lambda i: fits[i])
            return population[best_idx]

        def crossover(p1: List[int], p2: List[int]) -> Tuple[List[int], List[int]]:
            if n < 2 or rng.random() > self.crossover_rate:
                return list(p1), list(p2)
            point = rng.randint(1, n - 1)
            c1 = p1[:point] + p2[point:]
            c2 = p2[:point] + p1[point:]
            return c1, c2

        def mutate(chromosome: List[int]) -> List[int]:
            return [
                (1 - bit) if rng.random() < self.mutation_rate else bit
                for bit in chromosome
            ]

        # ----- Khởi tạo quần thể -----
        population = [repair(random_chromosome()) for _ in range(self.population_size)]

        best_chromosome = max(population, key=fitness)
        best_fitness = fitness(best_chromosome)

        for generation in range(self.generations):
            fits = [fitness(ind) for ind in population]

            gen_best_idx = max(range(len(population)), key=lambda i: fits[i])
            if fits[gen_best_idx] > best_fitness:
                best_fitness = fits[gen_best_idx]
                best_chromosome = population[gen_best_idx]

            # Elitism: giữ lại k cá thể tốt nhất
            elite_indices = sorted(range(len(population)), key=lambda i: fits[i], reverse=True)[: self.elitism_count]
            new_population = [population[i] for i in elite_indices]

            while len(new_population) < self.population_size:
                parent1 = tournament_select(population, fits)
                parent2 = tournament_select(population, fits)
                child1, child2 = crossover(parent1, parent2)
                child1 = repair(mutate(child1))
                child2 = repair(mutate(child2))
                new_population.append(child1)
                if len(new_population) < self.population_size:
                    new_population.append(child2)

            population = new_population

        total_value = sum(v for v, bit in zip(values, best_chromosome) if bit)
        selected_indices = [items[i].index for i in range(n) if best_chromosome[i] == 1]

        return total_value, selected_indices, {
            "generations": self.generations,
            "population_size": self.population_size,
            "seed": self.seed,
        }
