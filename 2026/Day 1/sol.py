from sys import stdin 
from collections import defaultdict
import heapq
import math

counter = defaultdict(int)
sol1 = 0
sol2 = 0
for line in stdin:
    counter[line.strip()] += 1
sol1 = math.prod(int(v) for v, _ in heapq.nlargest(3, counter.items(), key=lambda x: x[1]))
sol2 = math.prod(int(v) for v, _ in heapq.nsmallest(3, counter.items(), key=lambda x: x[1]))
print(sol1)
print(sol2)