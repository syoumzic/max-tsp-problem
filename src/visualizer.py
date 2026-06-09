import json
import logging
import sys
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

from src.generators.graph_algo import m
from src.settings import ROOT_DIR


def parse_json_output(path: str | Path) -> dict[str, dict[int, list[float]]]:
    """
    Парсит JSON файл, фильтрует задачи со статусом "Done" и высчитывает
    отношение приближенного решения к оптимальному (Приближенное / OPT).
    """
    result: dict[str, dict[int, list[float]]] = {
        'hassin': defaultdict(list),
        'serdyukov': defaultdict(list),
    }

    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for key, task_data in data.items():

        if task_data.get("status") == "Done":
            n = task_data.get("n")
            if n is None:
                continue

            n = int(n)
            optimal = task_data.get("optimal")

            serdyukov_opt = task_data.get("serdykov_optimal")
            hassin_opt = task_data.get("hassin_optimal")

            if optimal is not None and float(optimal) != 0.0:
                opt_val = float(optimal)

                if float(serdyukov_opt) / opt_val <= 0.1:
                    logging.warning(f"Значение для {key} не развёрнуто")
                    opt_val = -opt_val + n * m
                    continue

                if serdyukov_opt is not None:
                    ratio_s = float(serdyukov_opt) / opt_val
                    result['serdyukov'][n].append(ratio_s)

                if hassin_opt is not None:
                    ratio_h = float(hassin_opt) / opt_val
                    result['hassin'][n].append(ratio_h)

    return {algo: dict(d) for algo, d in result.items()}


def plot_approximation_ratio(data: dict[int, list[float]],
                             lower_bound: float,
                             bound_label: str = "5/6",
                             algo_name: str = "Алгоритм",
                             save_path: str | None = "chart.png",
                             show: bool = True) -> None:
    if not data:
        print(f"[{algo_name}] нет данных для построения графика.")
        return

    sizes = sorted(int(k) for k in data.keys())
    means, mins, maxs = [], [], []
    for size in sizes:
        values = data[size]
        means.append(sum(values) / len(values))
        mins.append(min(values))
        maxs.append(max(values))

    plt.figure(figsize=(10, 6))

    plt.vlines(x=sizes, ymin=mins, ymax=maxs,
               color='gray', linestyle='--', alpha=0.7,
               label='Разброс (min-max)', zorder=1)
    plt.scatter(sizes, mins, color='gray', marker='_', s=100, zorder=1)
    plt.scatter(sizes, maxs, color='gray', marker='_', s=100, zorder=1)

    plt.plot(sizes, means, marker='o', color='blue',
             linewidth=2.5, markersize=8,
             label=f'Среднее отношение ({algo_name})', zorder=2)

    plt.axhline(y=lower_bound, color='red', linestyle='-', linewidth=2,
                label=f'Гарантия алгоритма ({bound_label})', zorder=0)

    plt.title(f'Сравнение приближенного алгоритма "{algo_name}" с OPT',
              fontsize=14, pad=15)
    plt.xlabel('Количество вершин (n)', fontsize=12)
    plt.ylabel('Отношение (Приближенное / OPT) в долях', fontsize=12)
    plt.xticks(sizes)

    min_y = min(min(mins), lower_bound) - 0.05
    plt.ylim(min_y, 1.02)
    plt.grid(axis='y', linestyle=':', alpha=0.6)
    plt.legend(loc='lower right', fontsize=11)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=300)
        print(f"График сохранён: {save_path}")
    if show:
        plt.show()
    plt.close()


if __name__ == '__main__':
    logging.basicConfig(level="INFO", datefmt="%Y-%m-%d %H:%M:%S", format="%(asctime)s [%(levelname)s] %(message)s",
                        stream=sys.stdout)

    data = parse_json_output(ROOT_DIR / "neos_tasks_access.json")

    algo_configs = {
        'hassin': {
            'algo_name': 'Хассин-Рубинштейн',
            'lower_bound': 7 / 8,
            'bound_label': '7/8',
            'save_path': 'chart_hassin.png',
        },
        'serdyukov': {
            'algo_name': 'Косточка-Сердюков',
            'lower_bound': 5 / 6,
            'bound_label': '5/6',
            'save_path': 'chart_serdyukov.png',
        },
    }

    for algo, cfg in algo_configs.items():
        by_n = data.get(algo, {})
        plot_approximation_ratio(
            data=by_n,
            lower_bound=cfg['lower_bound'],
            bound_label=cfg['bound_label'],
            algo_name=cfg['algo_name'],
            save_path=cfg['save_path'],
            show=False,
        )

        if by_n:
            print(f"\n=== {cfg['algo_name']} ===")
            for n in sorted(by_n):
                values = by_n[n]
                avg = sum(values) / len(values)
                print(f"  n={n:>3}: count={len(values):>3}, "
                      f"avg={avg:.4f}, min={min(values):.4f}, max={max(values):.4f}")
