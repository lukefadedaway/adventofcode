from sys import stdin 

sol1 = ""
sol2 = ""
lines = [line.strip() for line in stdin]

seed = lines[0].split(": ")[1]
start = int(lines[1].split(": ")[1])
length = int(lines[2].split(": ")[1])

string = seed
n = 0
while len(string) < (start+length):
    string = string + string[n:2*n+1][::-1]
    n = n + 1

sol1 = string[start-1:start+length-1]

def solve(start, length):
    sizes = [len(seed)]
    n = 1
    while sizes[-1] < start + length - 1:
        sizes.append(sizes[-1] + n)
        n += 1
    positions = list(range(start - 1, start + length - 1))
    for n in range(len(sizes) - 1, 0, -1):
        old_length = sizes[n - 1]

        for i, p in enumerate(positions):
            if p >= old_length:
                positions[i] = 2 * (n - 1) - (p - old_length)

    return ''.join(seed[p] for p in positions)
    
sol2 = solve(start + 10**14, length)
print(sol1)
print(sol2)