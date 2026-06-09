import networkx as nx
import pulp
from networkx.classes import Graph


def get_max_2_factor(graph: Graph) -> Graph:
    prob = pulp.LpProblem("Max_2_Factor", pulp.LpMaximize)

    x = {}

    for u, v in graph.edges():
        u_node, v_node = (u, v) if u < v else (v, u)
        x[(u_node, v_node)] = pulp.LpVariable(f"x_{u_node}_{v_node}", 0, 1, cat="Binary")

    prob += pulp.lpSum(graph[u][v]['weight'] * var for (u, v), var in x.items())

    
    for node in graph.nodes():
        node_edges = []
        for neighbor in graph.neighbors(node):
            u_node, v_node = (node, neighbor) if node < neighbor else (neighbor, node)
            node_edges.append(x[(u_node, v_node)])
        prob += pulp.lpSum(node_edges) == 2

    
    prob.solve(pulp.PULP_CBC_CMD(msg=False))

    if pulp.LpStatus[prob.status] != 'Optimal':
        return None

    F = nx.Graph()
    F.add_nodes_from(graph.nodes())
    for (u, v), var in x.items():
        if pulp.value(var) > 0.5:
            F.add_edge(u, v, weight=graph[u][v]['weight'])

    return F

def cycle_vertices_in_order(F, component_nodes) -> list[Graph]:
    """Возвращает вершины цикла F[component_nodes] в порядке обхода."""
    sub = F.subgraph(component_nodes)
    start = next(iter(component_nodes))
    order = [start]
    prev = None
    current = start
    while True:
        neighbors = [u for u in sub.neighbors(current) if u != prev]
        if not neighbors:
            break
        nxt = neighbors[0]
        if nxt == start:
            break
        order.append(nxt)
        prev = current
        current = nxt
    return order
