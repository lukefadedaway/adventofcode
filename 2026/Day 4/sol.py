from sys import stdin 
from collections import defaultdict
import heapq
import math

sol1 = 0
sol2 = 0
lines = [line.strip() for line in stdin]

def shortest_pattern(s):
    n = len(s)

    for p in range(1, n + 1):
        pattern = [None] * p
        for i, char in enumerate(s):
            if char == '?':
                continue
            j = i % p
            if pattern[j] is None:
                pattern[j] = char
            elif pattern[j] != char:
                break
        else:
            return ''.join(c if c is not None else 'r' for c in pattern)
    return None

for l in lines:
    sol1 += len(shortest_pattern(l))
sol2 = len(shortest_pattern(''.join(lines)))
print(sol1)
print(sol2)