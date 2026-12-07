from sys import stdin 
import math
import networkx as nx
from ortools.sat.python import cp_model

sol1 = 0
sol2 = "0"
lines = [line.strip() for line in stdin]
graphset = set()

for line in lines:
    a, bs = line.split('-')
    for b in bs.split(','):
        graphset.add((a,b))
        graphset.add((b,a))
G = nx.Graph()
G.add_edges_from(list(graphset))
center = nx.center(G)
sol1 = int(center[0])

DIRECTIONS = [
    (1, 0), (-1, 0),
    (0, 1), (0, -1)
]

def reconstruct_graph(edges, known, timeout=60, workers=8):
    model = cp_model.CpModel()

    nodes = set()
    for a, b in edges:
        nodes.update((a, b))

    # Coordinate bounds: enough room for a connected graph
    # of this size.
    N = len(nodes)

    x = {
        n: model.new_int_var(-N, N, f"x_{n}")
        for n in nodes
    }
    y = {
        n: model.new_int_var(-N, N, f"y_{n}")
        for n in nodes
    }

    # Fix known coordinates
    for n, (px, py) in known.items():
        model.add(x[n] == px)
        model.add(y[n] == py)

    # Unique positions: all nodes have different coordinates.
    model.add_all_different(
        [x[n] * (2 * N + 1) + y[n] for n in nodes]
    )

    # Direction encoding for each edge.
    for i, (a, b) in enumerate(edges):
        directions = [
            model.new_bool_var(f"d_{i}_{j}")
            for j in range(4)
        ]

        model.add_exactly_one(directions)

        dx = [1, -1, 0, 0]
        dy = [0, 0, 1, -1]

        model.add(
            x[b] - x[a] ==
            sum(dx[j] * directions[j] for j in range(4))
        )
        model.add(
            y[b] - y[a] ==
            sum(dy[j] * directions[j] for j in range(4))
        )

    solver = cp_model.CpSolver()
    solver.parameters.log_search_progress = False
    solver.parameters.log_to_stdout = False
    solver.parameters.max_time_in_seconds = timeout
    solver.parameters.num_search_workers = workers
    solver.parameters.log_search_progress = True

    status = solver.solve(model)

    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print("No solution found:", solver.status_name(status))
        return None

    return {
        n: (solver.value(x[n]), solver.value(y[n]))
        for n in nodes
    }
    
known = {
    "1": (47,30),
    "2": (29,59),
    "3": (56, 35),
}

coords = reconstruct_graph(list(graphset), known)
sol2 = str(coords["2026"]).replace(' ', '')[1:-1]
print(sol1)
print(sol2)