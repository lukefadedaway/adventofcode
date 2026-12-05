from sys import stdin 
from collections import defaultdict
import heapq
import math
import re
from itertools import product
from collections import deque


sol1 = 0
sol2 = 0
lines = [line.strip() for line in stdin]
sol1items = set()
sol1items.add(0)
sol2items = {"0"}
queue = deque(["0"])

items = re.findall(r'\[(.*?)\]', lines[0])
for n in range(1, 4):
    for combo in product(items, repeat=n):
        b = "0"
        for c in combo:
            if len(c) == 1:
                if b == "0":
                    b = ""
                b = b + c
            elif c[0] == '*':
                b = str(int(b) * int(c[1:]))
            elif c[0] == '/':
                b = str(int(int(b) / int(c[1:])))
            elif "->" in c:
                b = b.replace(c[0], c[3])
            elif c == "oct":
                b = str(oct(int(b)))[2:]
            elif c == "bksp":
                b = b[:-1]
                if len(b) == 0:
                    b = "0"
        sol1items.add(int(b))
sol1 = sum(sol1items)

while queue:
    b = queue.popleft()
    for c in items:
        new_b = b
        if len(c) == 1:
            if new_b == "0":
                new_b = ""
            new_b += c
        elif c[0] == '*':
            new_b = str(int(new_b) * int(c[1:]))
        elif c[0] == '/':
            new_b = str(int(int(new_b) / int(c[1:])))
        elif "->" in c:
            new_b = new_b.replace(c[0], c[3])
        elif c == "oct":
            new_b = oct(int(new_b))[2:]
        elif c == "bksp":
            new_b = new_b[:-1]
            if len(new_b) == 0:
                new_b = "0"
        if len(new_b) > 4:
            continue
        if new_b not in sol2items:
            sol2items.add(new_b)
            queue.append(new_b)
sol2 = sum(int(x) for x in sol2items)

print(sol1)
print(sol2)