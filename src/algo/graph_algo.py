from pathlib import Path

import tsplib95
from networkx.classes import Graph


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
