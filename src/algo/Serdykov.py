import networkx as nx
from networkx import Graph

from src.algo.two_factor_algo import get_max_2_factor


class Serdyukov:
    def __init__(self, graph: Graph):
        """
        :param graph: полный взвешенный неориентированный граф G=(V,E)
                      с метрической весовой функцией w: E -> R+
        """
        self.graph = graph

    def _w(self, u, v) -> float:
        return self.graph[u][v]['weight']

    def solve(self) -> nx.Graph:

        F = get_max_2_factor(self.graph)

        cycles = [list(c) for c in nx.connected_components(F)]
        l = len(cycles)

        T = nx.Graph()
        T.add_nodes_from(self.graph.nodes)
        T.add_edges_from(F.edges(data=True))

        for Ci in cycles:
            sub = F.subgraph(Ci)

            if len(Ci) >= 3 and all(sub.degree(v) == 2 for v in Ci):
                u, v, _ = min(sub.edges(data='weight'), key=lambda e: e[2])
                T.remove_edge(u, v)

        T = self._complete_to_hamiltonian(T)
        return T

    def _complete_to_hamiltonian(self, H: Graph) -> nx.Graph:
        """
        Достраивает H (объединение непересекающихся простых путей и
        изолированных вершин) до гамильтонова цикла.
        Последовательно присоединяет очередную компоненту к текущему пути
        рёбром максимального веса между их концами, в конце замыкает цикл.
        """
        H = H.copy()
        H.add_nodes_from(self.graph.nodes)

        def endpoints_of(comp):
            """Концы компоненты: 2 вершины степени 1 для пути,
            одна и та же вершина (дважды) для изолированной."""
            sub = H.subgraph(comp)
            a, b = (v for v in comp if sub.degree(v) == 1)
            return a, b

        comps = list(nx.connected_components(H))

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
