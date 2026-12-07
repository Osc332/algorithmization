"""Задание 8. Замеры пяти функций на разных объёмах данных.

Запуск из корня репозитория:

    python lesson_08/measure_08.py

Печатает таблицу и сохраняет results_08.csv и results_08_k.csv.
"""

import csv
import random
from pathlib import Path
from statistics import median
from time import perf_counter

from algorithms_08 import (
    merge_intervals,
    unique_in_order_list,
    unique_in_order_set,
    window_sum_shift,
    window_sum_slices,
)

HERE = Path(__file__).parent
SIZES = [1_000, 2_000, 4_000, 8_000, 16_000]
K_SERIES_N = 10_000
K_SERIES = [1, 1_000, 2_500, 5_000, 7_500, 9_000, 10_000]


def make_numbers(n, seed=8):
    """Список из n различных целых чисел в случайном порядке."""
    generator = random.Random(seed)
    return generator.sample(range(10 * n), n)


def make_intervals(n, seed=8):
    """n интервалов [начало, конец]; конец больше начала на 0–5."""
    generator = random.Random(seed)
    result = []
    for _ in range(n):
        begin = generator.randrange(10 * n)
        result.append([begin, begin + generator.randint(0, 5)])
    return result


def measure_time(func, *args, repeats=5):
    """Медиана времени repeats вызовов func(*args), секунды."""
    timings = []
    for _ in range(repeats):
        started = perf_counter()
        func(*args)
        timings.append(perf_counter() - started)
    return median(timings)


def growth_ratios(times):
    """Во сколько раз выросло время при каждом удвоении n."""
    if len(times) < 2:
        return []
    return [times[i] / times[i - 1] for i in range(1, len(times))]


def measure_k_series(n, ks, repeats=3):
    """Пары (k, секунды) для window_sum_slices при разных k."""
    data = make_numbers(n)
    pairs = []
    for k in ks:
        pairs.append((k, measure_time(window_sum_slices, data, k, repeats=repeats)))
    return pairs


EXPERIMENTS = [
    ("window_sum_slices", window_sum_slices, lambda n: (make_numbers(n), n // 2), 3),
    ("window_sum_shift", window_sum_shift, lambda n: (make_numbers(n), n // 2), 15),
    ("merge_intervals", merge_intervals, lambda n: (make_intervals(n),), 15),
    ("unique_in_order_list", unique_in_order_list, lambda n: (make_numbers(n),), 3),
    ("unique_in_order_set", unique_in_order_set, lambda n: (make_numbers(n),), 15),
]


def main():
    table = []
    header = f"{'функция':<22}" + "".join(f"{n:>12}" for n in SIZES)
    print(header)
    for name, func, args_builder, repeats in EXPERIMENTS:
        timings = []
        for n in SIZES:
            arguments = args_builder(n)
            seconds = measure_time(func, *arguments, repeats=repeats)
            timings.append(seconds)
            table.append((name, n, seconds))
        print(f"{name:<22}" + "".join(f"{t:>12.6f}" for t in timings))
        ratios = growth_ratios(timings)
        print(f"{'  рост при удвоении':<22}{'':>12}" + "".join(f"{r:>12.2f}" for r in ratios))

    with open(HERE / "results_08.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["function", "n", "seconds"])
        writer.writerows(table)

    print(f"\nwindow_sum_slices при n = {K_SERIES_N}:")
    k_pairs = measure_k_series(K_SERIES_N, K_SERIES)
    for k, seconds in k_pairs:
        print(f"  k = {k:>6}: {seconds:.6f} с")

    with open(HERE / "results_08_k.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["k", "seconds"])
        writer.writerows(k_pairs)


if __name__ == "__main__":
    main()