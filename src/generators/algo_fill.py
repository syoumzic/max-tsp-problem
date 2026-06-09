import logging
import sys
from datetime import datetime
from pathlib import Path

from networkx import Graph

from src.algo.Hussin import Hussin
from src.algo.Serdykov import Serdyukov
from src.generators.common import get_neos_client, load, save
from src.settings import ROOT_DIR

DATASET_DIR = ROOT_DIR / "datasets"

logging.basicConfig(level="INFO", datefmt="%Y-%m-%d %H:%M:%S", format="%(asctime)s [%(levelname)s] %(message)s",
                    stream=sys.stdout)
jobs = load()
times = 50


def load_graph(path: Path) -> Graph:
    graph = Graph()
    dimension = 0
    is_matrix_section = False
    matrix_values = []

    with open(path, 'r', encoding='utf-8') as file:
        for line in file:
            line = line.strip()

            if not line or line == "EOF":
                continue

            if line.startswith("DIMENSION"):
                dimension = int(line.split(":")[1].strip())
                continue

            if line.startswith("EDGE_WEIGHT_SECTION"):
                is_matrix_section = True
                continue

            if is_matrix_section:
                matrix_values.extend([float(x) if '.' in x else int(x) for x in line.split()])

    edges = []
    for i in range(dimension):
        for j in range(dimension):
            if i != j:
                weight = matrix_values[i * dimension + j]

                edges.append((i + 1, j + 1, weight))

    graph.add_weighted_edges_from(edges)

    return graph

for i in range(1, times + 1):
    for n in [100, 200, 500, 600, 1000]:
        job_key = f"{n}_{i}"
        job = jobs[job_key]

        if job["status"] != "Optimal Found":
            continue

        filename = f"random{n}_{i}.tsp"
        graph = load_graph(DATASET_DIR / filename)
        logging.info(f"Поиск оптимума {job_key} для алгоритма Сердюкова ")
        serdykov_opt = Serdyukov(graph).solve().size(weight='weight')

        logging.info(f"Поиск оптимума {job_key} для алгоритма Хассина ")
        hassin_opt = Hussin(graph).solve().size(weight='weight')

        job["status"] = "Done"
        job["serdykov_optimal"] = serdykov_opt
        job["hassin_optimal"] = hassin_opt
        job["uptime"] = datetime.now().isoformat()
        save(jobs)

        logging.info(f"Задача {job_key} успешно обработана локальными алгоритмами.")
