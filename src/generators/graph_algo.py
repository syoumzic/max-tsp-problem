import itertools
import random

import tsplib95
from networkx import Graph
from tsplib95.models import StandardProblem

POINT_RANGE = (0, 1000)
m = 1e5

def random_graphs(n: int, iter: int) -> (StandardProblem, StandardProblem):
    def get_random_graph() -> Graph:
        points = [(random.randint(POINT_RANGE[0], POINT_RANGE[1]), random.randint(POINT_RANGE[0], POINT_RANGE[1])) for _
                  in range(n)]
        edges = [(i, j, {"weight": int(tsplib95.distances.euclidean(points[i], points[j]))}) for i, j in
                 itertools.combinations(range(n), 2)]
        graph = Graph()
        graph.add_edges_from(edges)
        return graph

    def get_invert_graph(graph: Graph) -> Graph:
        invert_graph = Graph()
        edges = [(i, j, {"weight": int(m - data["weight"])}) for i, j, data in graph.edges(data=True)]
        invert_graph.add_edges_from(edges)

        return invert_graph

    def tsp_task(graph: Graph, filename: str) -> StandardProblem:
        problem = tsplib95.models.StandardProblem()
        problem.name = filename
        problem.type = "TSP"
        problem.dimension = graph.number_of_nodes()
        problem.edge_weight_type = "EXPLICIT"
        problem.edge_weight_format = "FULL_MATRIX"
        problem.edge_weights = [[int(graph.get_edge_data(u, v)['weight']) if u != v else 0 for u in graph.nodes()] for v
                                in graph.nodes()]
        return problem

    graph = get_random_graph()
    invert_graph = get_invert_graph(graph)

    task = tsp_task(graph, f"random{n}_{iter}.tsp")
    reverse_task = tsp_task(invert_graph, f"rev_random{n}_{iter}.tsp")

    return task, reverse_task
