"""Задание 8. Графики по замерам из measure_08.py.

Запуск из корня репозитория:

    python lesson_08/plot_08.py
"""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
SCREENS = HERE / "screens"


def read_results():
    """{имя функции: ([n, ...], [секунды, ...])}."""
    data = defaultdict(lambda: ([], []))
    with open(HERE / "results_08.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            sizes, times = data[row["function"]]
            sizes.append(int(row["n"]))
            times.append(float(row["seconds"]))
    return data


def read_k_results():
    """([k, ...], [секунды, ...])."""
    ks, times = [], []
    with open(HERE / "results_08_k.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            ks.append(int(row["k"]))
            times.append(float(row["seconds"]))
    return ks, times


def plot_linear(series):
    """График 1: время от n на обычных осях."""
    fig, ax = plt.subplots(figsize=(10, 6))
    for name, (sizes, times) in series.items():
        ax.plot(sizes, times, marker="o", label=name)
    ax.set_title("Время от размера входа")
    ax.set_xlabel("n, элементов")
    ax.set_ylabel("время, с")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.savefig(SCREENS / "01-lineinyi.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_log_log(series):
    """График 2: логарифмические оси."""
    fig, ax = plt.subplots(figsize=(10, 6))
    for name, (sizes, times) in series.items():
        ax.plot(sizes, times, marker="o", label=name)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title("Время от размера входа (логарифмические оси)")
    ax.set_xlabel("n, элементов")
    ax.set_ylabel("время, с")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.savefig(SCREENS / "02-log-log.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


def plot_k(ks, times):
    """График 3: время от k при постоянном n."""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(ks, times, marker="o", color="tab:orange",
            label="window_sum_slices (n = 10 000)")
    ax.set_title("Время window_sum_slices от длины окна k при постоянном n")
    ax.set_xlabel("k, длина окна")
    ax.set_ylabel("время, с")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.savefig(SCREENS / "03-ot-k.png", dpi=120, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    SCREENS.mkdir(exist_ok=True)
    results = read_results()
    plot_linear(results)
    plot_log_log(results)
    plot_k(*read_k_results())
    print("Графики сохранены в", SCREENS)