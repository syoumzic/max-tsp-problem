import networkx as nx
from networkx.classes import Graph
import pulp


def max_matching(graph: Graph) -> Graph:
    """Строит максимальное совершенное (по весу) паросочетание."""
    nodes = list(graph.nodes())
    prob = pulp.LpProblem("Max_Matching", pulp.LpMaximize)
    x = {}

    for u, v in graph.edges():
        u_node, v_node = (u, v) if u < v else (v, u)
        x[(u_node, v_node)] = pulp.LpVariable(f"m_{u_node}_{v_node}", 0, 1, cat="Binary")

    prob += pulp.lpSum(graph[u][v]['weight'] * var for (u, v), var in x.items())

    for node in nodes:
        node_edges = []
        for neighbor in graph.neighbors(node):
            u_node, v_node = (node, neighbor) if node < neighbor else (neighbor, node)
            node_edges.append(x[(u_node, v_node)])
        prob += pulp.lpSum(node_edges) <= 1

    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    M = nx.Graph()
    M.add_nodes_from(graph.nodes(data=True))
    for (u, v), var in x.items():
        if pulp.value(var) > 0.5:
            M.add_edge(u, v, weight=graph[u][v]['weight'])

    return M
