"""
The Kingdom of Algorithmia [ 2024 ]
Quest 20: Gliding Finale
https://everybody.codes/event/2024/quests/20
"""
from ecd import data
import heapq
import itertools as it


def parsed(data):
    lines = data.splitlines()
    space = set()
    plus = set()
    minus = set()
    goals = {}
    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            z = complex(x, y)
            if c == "#":
                continue
            space.add(z)
            if c == "+":
                plus.add(z)
            elif c == "-":
                minus.add(z)
            elif c != ".":
                goals[c] = z
    goals = dict(sorted(goals.items()))
    return space, plus, minus, goals


space, plus, minus, goals = parsed(data["1"])
# altitude, time remaining, tiebreak (int), prev pos (complex), current pos (complex)
pq = [(1000, 100, -1, -1j, goals["S"])]
best = {}
tie = it.count()
while pq:
    h0, t0, _tie, z_prev, z0 = heapq.heappop_max(pq)
    key = t0, z_prev, z0
    if best.get(key, h0 - 1) < h0:
        best[key] = h0
        if t0 > 0:
            t1 = t0 - 1
            for dz in -1j, 1, 1j, -1:
                z1 = z0 + dz
                if z1 in space and z1 != z_prev:
                    if z1 in plus:
                        h1 = h0 + 1
                    elif z1 in minus:
                        h1 = h0 - 2
                    else:
                        h1 = h0 - 1
                    heapq.heappush_max(pq, (h1, t1, next(tie), z0, z1))

result = max([h for (t, _, _), h in best.items() if t == 0])
print("Part 1:", result)


def moves_table(space, plus, minus):
    moves = {z: [] for z in space}  # {z0: [(z1, altitude loss, ...)]
    for z0, move in moves.items():
        # for dz in -1j, 1, 1j, -1:
        for dz in -1, -1j, 1, 1j:
            z1 = z0 + dz
            if z1 in plus:
                move.append((z1, -1))
            elif z1 in minus:
                move.append((z1, 2))
            elif z1 in space:
                move.append((z1, 1))
    return moves


def path_generator(z_prev, z_start, z_target, moves):
    best = {}  # lowest altitude loss seen so far
    layer0 = {(z_prev, z_start): 0}
    t = 0
    while layer0:
        layer1 = {}
        arrivals = []
        for (z_prev, z0), dh0 in layer0.items():
            best[z_prev, z0] = dh0
            if z0 == z_target:
                arrivals.append(dh0)
            for z1, delta in moves[z0]:
                if z1 == z_prev:
                    continue  # no backtracking
                dh1 = dh0 + delta
                k = z0, z1
                if dh1 < best.get(k, dh1 + 1) and dh1 < layer1.get(k, dh1 + 1):
                    layer1[k] = dh1
        for dh in sorted(arrivals):
            yield t, dh
        layer0 = layer1
        t += 1


space, plus, minus, goals = parsed(data["2"])
moves = moves_table(space, plus, minus)
path_gens = {}
path_gens["SA"] = path_generator(goals["S"] - 1j, goals["S"], goals["A"], moves)
path_gens["AB"] = path_generator(goals["A"] - 1j, goals["A"], goals["B"], moves)
path_gens["BC"] = path_generator(goals["B"] + 1j, goals["B"], goals["C"], moves)
path_gens["CS"] = path_generator(goals["C"] - 1, goals["C"], goals["S"], moves)
search_depth = {
    "SA": 50,
    "AB": 60,
    "BC": 20,
    "CS": 40,
}
paths = []
for k, v in search_depth.items():
    paths.append([next(path_gens[k]) for _ in range(v)])

best = {0: 0}
for path in paths:
    new_best = {}
    for dh0, t0 in best.items():
        for t, dh in path:
            if t0 + t < new_best.get(dh0 + dh, t0 + t + 1):
                new_best[dh0 + dh] = t0 + t
    best = new_best
result = min(t for dh, t in best.items() if dh <= 0)
print("Part 2:", result)


space, plus, minus, goals = parsed(data["3"])
z0 = goals["S"]
zP = min(plus, key=lambda z: abs(z - z0))
dx0 = int(abs(z0.real - zP.real))
dy0 = int(abs(z0.imag - zP.imag))
h = 384_400
result = 0
h -= dx0
while h:
    result += 1
    h += -1 if (result - dy0) % 4 else 1
print("Part 3:", result)
