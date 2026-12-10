from collections import deque
from itertools import permutations, count
from heapq import heappush, heappop
from sys import stdin
import math

DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1), 
    (0, 1),
    (0, 0)
]

def solve_maze(grid):
    rows = len(grid)
    cols = len(grid[0])
    robots = []
    destinations = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '@':
                robots.append((r, c))
            elif grid[r][c] == 'S':
                destinations.append((r, c))
    n = len(robots)
    if n != len(destinations):
        return -1
    if n == 0:
        return 0
    heuristics = {}
    for goal in destinations:
        dist = {goal: 0}
        queue = deque([goal])
        while queue:
            r, c = queue.popleft()
            for dr, dc in DIRECTIONS[:4]:
                nr, nc = r + dr, c + dc
                pos = (nr, nc)
                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                if grid[nr][nc] == '#':
                    continue
                if pos in dist:
                    continue
                dist[pos] = dist[(r, c)] + 1
                queue.append(pos)
        heuristics[goal] = dist

    def find_path(start, goal, constraints):
        heuristic = heuristics[goal]
        if start not in heuristic:
            return None
        vertex_constraints = set()
        edge_constraints = set()
        max_constraint_time = 0
        for constraint in constraints:
            kind = constraint[0]
            t = constraint[1]
            max_constraint_time = max(
                max_constraint_time, t
            )
            if kind == 'v':
                vertex_constraints.add((t, constraint[2]))
            else:
                edge_constraints.add(
                    (t, constraint[2], constraint[3])
                )
        if (0, start) in vertex_constraints:
            return None
        serial = count()
        initial = (start, 0)
        heap = []
        heappush(heap, (
            heuristic[start],
            0,
            next(serial),
            initial
        ))
        best_g = {initial: 0}
        parent = {initial: None}
        while heap:
            f, g, _, state = heappop(heap)
            if g != best_g.get(state):
                continue
            pos, t = state
            if pos == goal and t >= max_constraint_time:
                path = []
                current = state
                while current is not None:
                    path.append(current[0])
                    current = parent[current]
                return path[::-1]
            r, c = pos
            for dr, dc in DIRECTIONS:
                nr = r + dr
                nc = c + dc
                next_pos = (nr, nc)
                next_time = t + 1
                if t >= max_constraint_time and (dr, dc) == (0, 0):
                    continue
                if not (0 <= nr < rows and 0 <= nc < cols):
                    continue
                if grid[nr][nc] == '#':
                    continue
                if (next_time, next_pos) in vertex_constraints:
                    continue
                if (next_time, pos, next_pos) in edge_constraints:
                    continue
                next_state = (next_pos, next_time)
                new_g = g + (next_pos != pos)
                if new_g >= best_g.get(
                    next_state, float('inf')
                ):
                    continue
                h = heuristic.get(next_pos)
                if h is None:
                    continue
                best_g[next_state] = new_g
                parent[next_state] = state
                heappush(heap, (
                    new_g + h,
                    new_g,
                    next(serial),
                    next_state
                ))
        return None

    def position_at(path, t):
        return path[min(t, len(path) - 1)]

    def find_conflict(paths):
        horizon = max(len(p) for p in paths) - 1
        for t in range(1, horizon + 1):
            previous = [
                position_at(p, t - 1) for p in paths
            ]
            current = [
                position_at(p, t) for p in paths
            ]
            for i in range(n):
                for j in range(i + 1, n):
                    if current[i] == current[j]:
                        return (
                            i, j, 'v', t,
                            current[i]
                        )
                    if (
                        previous[i] == current[j]
                        and previous[j] == current[i]
                        and previous[i] != current[i]
                    ):
                        return (
                            i, j, 'e', t,
                            previous[i], current[i],
                            previous[j], current[j]
                        )
        return None

    def cbs(assigned_goals):
        constraints = [
            frozenset() for _ in range(n)
        ]
        paths = []
        for i in range(n):
            path = find_path(
                robots[i],
                assigned_goals[i],
                constraints[i]
            )
            if path is None:
                return None
            paths.append(path)
        def total_cost(paths):
            return sum(len(p) - 1 for p in paths)
        serial = count()
        open_list = []
        heappush(open_list, (
            total_cost(paths),
            next(serial),
            constraints,
            paths
        ))
        visited = set()
        while open_list:
            cost, _, constraints, paths = heappop(open_list)
            key = tuple(constraints)
            if key in visited:
                continue
            visited.add(key)
            conflict = find_conflict(paths)
            if conflict is None:
                return cost
            i, j, kind, t, *data = conflict
            if kind == 'v':
                branches = [
                    (i, ('v', t, data[0])),
                    (j, ('v', t, data[0]))
                ]
            else:
                branches = [
                    (i, ('e', t, data[0], data[1])),
                    (j, ('e', t, data[2], data[3]))
                ]
            for robot, new_constraint in branches:
                new_constraints = list(constraints)
                new_constraints[robot] = (
                    constraints[robot] | {new_constraint}
                )
                new_path = find_path(
                    robots[robot],
                    assigned_goals[robot],
                    new_constraints[robot]
                )
                if new_path is None:
                    continue
                new_paths = list(paths)
                new_paths[robot] = new_path
                heappush(open_list, (
                    total_cost(new_paths),
                    next(serial),
                    new_constraints,
                    new_paths
                ))
        return None
    best = float('inf')
    for assignment in permutations(destinations):
        lower_bound = 0
        possible = True
        for i in range(n):
            d = heuristics[assignment[i]].get(robots[i])
            if d is None:
                possible = False
                break
            lower_bound += d
        if not possible or lower_bound >= best:
            continue
        result = cbs(assignment)
        if result is not None:
            best = min(best, result)
    return best if best != float('inf') else -1

def solve_all(text):
    mazes = []
    current = []
    for line in text.splitlines():
        if line.strip():
            current.append(line.strip())
        elif current:
            mazes.append(current)
            current = []
    if current:
        mazes.append(current)
    results = []
    for maze in mazes:
        results.append(solve_maze(maze))
    return results
    
def solve_maze_together(grid):
    rows = len(grid)
    cols = len(grid[0])
    visited = set()
    regions = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '#' or (r, c) in visited:
                continue
            queue = deque([(r, c)])
            visited.add((r, c))
            cells = []
            robots = []
            shelters = []
            while queue:
                pos = queue.popleft()
                cells.append(pos)
                pr, pc = pos
                if grid[pr][pc] == '@':
                    robots.append(pos)
                elif grid[pr][pc] == 'S':
                    shelters.append(pos)
                for dr, dc in DIRECTIONS:
                    nr = pr + dr
                    nc = pc + dc
                    nxt = (nr, nc)
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        continue
                    if grid[nr][nc] == '#':
                        continue
                    if nxt in visited:
                        continue
                    visited.add(nxt)
                    queue.append(nxt)
            if robots:
                if len(robots) != 1:
                    raise ValueError(
                        "A region contains more than one robot."
                    )
                if not shelters:
                    return -1
                regions.append({
                    'start': robots[0],
                    'shelters': set(shelters),
                    'cells': cells
                })
    if not regions:
        return 0
    transitions = []
    for region in regions:
        cell_set = set(region['cells'])
        robot_transitions = {}
        for r, c in region['cells']:
            moves = []
            for dr, dc in DIRECTIONS:
                nr = r + dr
                nc = c + dc
                nxt = (nr, nc)
                if nxt in cell_set:
                    moves.append(nxt)
                else:
                    moves.append((r, c))
            robot_transitions[(r, c)] = tuple(moves)
        transitions.append(robot_transitions)    start = tuple(region['start'] for region in regions)
    shelter_sets = [region['shelters'] for region in regions]
    def finished(state):
        return all(state[i] in shelter_sets[i] for i in range(len(state)))
    queue = deque([(start, 0)])
    visited_states = {start}
    while queue:
        state, steps = queue.popleft()
        if finished(state):
            return steps
        for direction in range(4):
            new_state = tuple(transitions[i][state[i]][direction] for i in range(len(state)))
            if new_state == state:
                continue
            if new_state in visited_states:
                continue
            visited_states.add(new_state)
            queue.append((new_state, steps + 1))
    return -1

def solve_all_together(text):
    mazes = []
    current = []
    for line in text.splitlines():
        if line.strip():
            current.append(line.strip())
        elif current:
            mazes.append(current)
            current = []
    if current:
        mazes.append(current)
    return [solve_maze_together(maze) for maze in mazes]

input_text = ''.join([line for line in stdin])
results = solve_all(input_text)
results2 = solve_all_together(input_text)
sol1 = math.prod(results)
sol2 = math.prod(results2)
print(sol1)
print(sol2)