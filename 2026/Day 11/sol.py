from collections import deque
from itertools import permutations, count
from heapq import heappush, heappop
import sys
import re
import math

sol1 = 0
sol2 = 0

TARGET = 2026
lines = [line.strip() for line in sys.stdin if line.strip()]
intervals = [(TARGET, TARGET + 1)]

def merge(intervals):
    intervals.sort()
    result = []
    for lo, hi in intervals:
        if lo >= hi:
            continue
        if result and lo <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], hi))
        else:
            result.append((lo, hi))
    return result

def solve(line, intervals):
    match = re.fullmatch(
        r'acc\s*=\s*(.*?)\s+if\s+acc\s*([<>])\s*(-?\d+)',
        line
    )
    condition = None
    if match:
        expression, operator, threshold = match.groups()
        condition = (operator, int(threshold))
    else:
        expression = line.split("=", 1)[1].strip()
    match = re.fullmatch(r'acc\s*\+\s*(-?\d+)', expression)
    if match:
        kind, c = "add", int(match.group(1))
    else:
        match = re.fullmatch(r'(-?\d+)\s*-\s*acc', expression)
        if not match:
            raise ValueError(f"Unknown expression: {line}")
        kind, c = "sub", int(match.group(1))
    result = []
    for lo, hi in intervals:
        if kind == "add":
            a, b = lo - c, hi - c
        else:
            a, b = c - hi + 1, c - lo + 1
        if condition:
            operator, threshold = condition
            if operator == "<":
                b = min(b, threshold)
            else:
                a = max(a, threshold + 1)
            if a < b:
                result.append((a, b))
            if operator == "<":
                a, b = max(lo, threshold), hi
            else:
                a, b = lo, min(hi, threshold + 1)
            if a < b:
                result.append((a, b))
        else:
            result.append((a, b))
    return merge(result)

for line in reversed(lines):
    intervals = solve(line, intervals)
sol2 = sum(hi - lo for lo, hi in intervals)

acc = 2026
for line in lines:
    line = line.strip()
    if not line:
        continue

    if " if " in line and " else " not in line:
        line += " else acc"

    exec(line)

sol1 = acc
print(sol1)
print(sol2)