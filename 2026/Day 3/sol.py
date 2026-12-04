from sys import stdin 
from collections import defaultdict
import heapq
import math

sol1 = 0
sol2 = 0
lines = [line for line in stdin]
maxn = len(lines[0])
positions = [
    (line_num, index)
    for line_num, line in enumerate(lines)
    for index, char in enumerate(line.rstrip('\n'))
    if char == '#'
]
positions_set = set(positions)

for a, b in positions:
    for n in range(1, maxn + 1):
        if (
            (a, b + n) in positions_set
            and (a + n, b) in positions_set
            and (a + n, b + n) in positions_set
        ):
            sol1 += 1
for i, (a, b) in enumerate(positions):
    for c, d in positions[i+1:]:
        dx = c - a
        dy = d - b

        # Rotate 90 degrees clockwise
        r = (a - dy, b + dx)
        s = (c - dy, d + dx)
        if r in positions_set and s in positions_set:
            sol2 += 1

        # Rotate 90 degrees counterclockwise
        r = (a + dy, b - dx)
        s = (c + dy, d - dx)
        if r in positions_set and s in positions_set:
            sol2 += 1
sol2 /= 4
print(sol1)
print(int(sol2))