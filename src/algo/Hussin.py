import logging
import random
from itertools import product

import networkx as nx
from typing import List

from networkx import Graph

from src.algo.matching_algo import max_matching
from src.algo.two_factor_algo import get_max_2_factor


class Hussin:
    def __init__(self, graph: Graph):
        self.graph = graph

    def _w(self, u, v) -> float:
        return self.graph[u][v]['weight']

    def solve(self) -> Graph:
        F = get_max_2_factor(self.graph)
        M = max_matching(self.graph)

        cycles = [list(c) for c in nx.connected_components(F)]
        l = len(cycles)

        T1 = nx.Graph()
        T1.add_nodes_from(self.graph.nodes)
        T1.add_edges_from(F.edges(data=True))

        T2 = nx.Graph()
        T2.add_nodes_from(self.graph.nodes)
        T2.add_edges_from(M.edges(data=True))

        path_ends = []
        for Ci in cycles:
            sub = F.subgraph(Ci)
            free_edges = [(u, v) for u, v in sub.edges if not M.has_edge(u, v)]

            hi = random.choice(free_edges)
            T1.remove_edge(*hi)
            T2.add_edge(*hi, weight=self._w(*hi))
            path_ends.extend(hi)

        S = [v for v in T2.nodes if T2.degree(v) == 1]

        random.shuffle(S)
        for i in range(0, len(S) - 1, 2):
            a, b = S[i], S[i + 1]
            T2.add_edge(a, b, weight=self._w(a, b))

        self._remove_min_edge_in_each_cycle(T2)

        T2 = self._complete_to_hamiltonian(T2)
        T1 = self._complete_to_hamiltonian(T1)

        return T1 if T1.size(weight='weight') > T2.size(weight='weight') else T2

    @staticmethod
    def _remove_min_edge_in_each_cycle(H: nx.Graph) -> None:
        for comp in list(nx.connected_components(H)):
            sub = H.subgraph(comp)

            if len(comp) >= 3 and all(sub.degree(v) == 2 for v in comp):
                u, v, _ = min(sub.edges(data='weight'), key=lambda e: e[2])
                H.remove_edge(u, v)

    def _complete_to_hamiltonian(self, H: nx.Graph) -> nx.Graph:
        """
        Достраивает H (объединение непересекающихся простых путей и
        изолированных вершин) до гамильтонова цикла.
        Последовательно присоединяет очередную компоненту к текущему пути
        рёбром максимального веса между их концами, в конце замыкает цикл.
        """
        comps = list(nx.connected_components(H))

        if self.is_one_cycle(comps, H):
            return H

        H = H.copy()
        H.add_nodes_from(self.graph.nodes)

        def endpoints_of(comp):
            """Концы компоненты: 2 вершины степени 1 для пути,
            одна и та же вершина (дважды) для изолированной."""
            sub = H.subgraph(comp)
            a, b = (v for v in comp if sub.degree(v) == 1)
            return a, b


        cur_a, cur_b = endpoints_of(comps[0])

        for comp in comps[1:]:
            na, nb = endpoints_of(comp)

            u, v = max(
                ((x, y) for x in {cur_a, cur_b} for y in {na, nb}),
                key=lambda e: self._w(*e),
            )
            H.add_edge(u, v, weight=self._w(u, v))

            cur_a = cur_b if u == cur_a else cur_a
            cur_b = nb if v == na else na

        H.add_edge(cur_a, cur_b, weight=self._w(cur_a, cur_b))

        return H

    @staticmethod
    def is_one_cycle(comp, sub: Graph) -> bool:
        return len([v for v in comp if sub.degree(v) == 1]) == 0

    def _tour_weight(self, tour: List) -> float:
        if not tour:
            return 0.0
        k = len(tour)
        return sum(self._w(tour[i], tour[(i + 1) % k]) for i in range(k))
