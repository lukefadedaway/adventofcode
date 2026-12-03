from sys import stdin 
import math

points = {'r': 1, 'o': 2, 'y': 3, 'g': 4, 'b': 5, 'v': 6}
sol1 = 0
sol2 = 0
line = stdin.readline().strip()
linelist = [c for c in line]
current = 1

def ranking(a, b):
    if(points[b] <= a):
        return (6+points[b]) - a
    return points[b] - a

for c in line:
    if(points[c] <= current):
        sol1 += (6+points[c]) - current
    else:
        sol1 += points[c] - current
    current = points[c]
current = 1
while len(linelist) > 0:
    linelist.sort(key=lambda b: ranking(current, b), reverse=False)
    temp = linelist.pop()
    sol2 += ranking(current, temp)
    current = points[temp]
print(sol1)
print(sol2)