from sys import stdin 
import math
import re
from collections import defaultdict, deque
from sympy import symbols, Eq, solve, simplify


sol1 = (0,0)
sol2 = 0
lines = [line.strip() for line in stdin]

absolute_re = re.compile(
    r"^([A-Z]+) is at (-?\d+),(-?\d+)$"
)

offset_re = re.compile(
    r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$"
)

midpoint_re = re.compile(
    r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$"
)

def parse_instructions(lines):
    absolute = {}
    offsets = []
    midpoints = []
    locations = set()
    for line in lines:
        if m := absolute_re.match(line):
            name, x, y = m.groups()
            absolute[name] = (int(x), int(y))
            locations.add(name)
        elif m := offset_re.match(line):
            name, dx, dy, source = m.groups()
            offsets.append((name, int(dx), int(dy), source))
            locations.update([name, source])
        elif m := midpoint_re.match(line):
            name, a, b = m.groups()
            midpoints.append((name, a, b))
            locations.update([name, a, b])
    return absolute, offsets, midpoints, locations


def propagate(absolute, offsets, midpoints):
    changed = True
    while changed:
        changed = False
        for name, dx, dy, source in offsets:
            if source in absolute and name not in absolute:
                x, y = absolute[source]
                absolute[name] = (x + dx, y + dy)
                changed = True
            elif name in absolute and source not in absolute:
                x, y = absolute[name]
                absolute[source] = (x - dx, y - dy)
                changed = True
        for name, a, b in midpoints:
            if a in absolute and b in absolute and name not in absolute:
                ax, ay = absolute[a]
                bx, by = absolute[b]
                absolute[name] = (
                    (ax + bx) / 2,
                    (ay + by) / 2
                )
                changed = True
            elif name in absolute and a in absolute and b not in absolute:
                nx, ny = absolute[name]
                ax, ay = absolute[a]
                absolute[b] = (2 * nx - ax, 2 * ny - ay)
                changed = True
            elif name in absolute and b in absolute and a not in absolute:
                nx, ny = absolute[name]
                bx, by = absolute[b]
                absolute[a] = (2 * nx - bx, 2 * ny - by)
                changed = True
    return absolute


def solve_remaining(absolute, offsets, midpoints, locations):
    unknown = sorted(locations - absolute.keys())
    if not unknown:
        return absolute
    variables = {}
    for name in unknown:
        variables[name] = symbols(f"x_{name} y_{name}")
    def coordinate(name, axis):
        if name in absolute:
            return absolute[name][axis]
        return variables[name][axis]
    equations = []
    for name, dx, dy, source in offsets:
        equations.append(
            Eq(coordinate(name, 0), coordinate(source, 0) + dx)
        )
        equations.append(
            Eq(coordinate(name, 1), coordinate(source, 1) + dy)
        )

    for name, a, b in midpoints:
        equations.append(
            Eq(2 * coordinate(name, 0),
               coordinate(a, 0) + coordinate(b, 0))
        )
        equations.append(
            Eq(2 * coordinate(name, 1),
               coordinate(a, 1) + coordinate(b, 1))
        )
    all_vars = []
    for name in unknown:
        all_vars.extend(variables[name])
    result = solve(equations, all_vars, dict=True)
    if not result:
        raise ValueError("No solution found (inconsistent instructions).")
    solution = result[0]
    for name in unknown:
        x_var, y_var = variables[name]
        if x_var not in solution or y_var not in solution:
            # print(f"Warning: {name} is not uniquely determined.")
            continue
        absolute[name] = (
            simplify(solution[x_var]),
            simplify(solution[y_var])
        )
    return absolute
    
absolute, offsets, midpoints, locations = parse_instructions(lines)
propagate(absolute, offsets, midpoints)
absolute = solve_remaining(
    absolute, offsets, midpoints, locations
)

if "SHOVEL" not in absolute or "X" not in absolute:
    print("Could not be uniquely determined.")
else:
    x,y = absolute["SHOVEL"]
    sol1 = (int(x), int(y))
    x,y = absolute["X"]
    sol2 = (int(x), int(y))
print(sol1)
print(sol2)