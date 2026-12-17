"""
Lord of the Wings [ 2026 ]
Quest 17: The Lavairynth
https://everybody.codes/event/2026/quests/17
"""
from collections import deque
from ecd import data


def parsed(data):
    grid = {}
    lines = data.splitlines()
    h = len(lines)
    [w] = {len(x) for x in lines}
    for y, line in enumerate(lines):
        for x, c in enumerate(line):
            grid[complex(x, y)] = c
    return h, w, grid


dz4 = -1, -1j, 1, 1j
dz8 = dz4 + (-1-1j, 1-1j, 1+1j, -1+1j)


def bfs(grid, target, start=0, on="#", dzs=dz4):
    q = deque([(start, 0)])
    seen = set()
    while q:
        z, d = q.popleft()
        if z == target:
            seen.add(z)
            return d, seen
        if z not in seen:
            seen.add(z)
            for dz in dzs:
                if grid.get(z + dz) == on:
                    q.append((z + dz, d + 1))
    return None, seen


h, w, grid = parsed(data["1"])
result, _seen = bfs(grid, target=complex(w - 1, h - 1))
print("Part 1:", result)


_h, _w, grid = parsed(data["2"])
result = sum(sum(grid.get(z + dz, ".") == "." for dz in dz4) for z, v in grid.items() if v == "#")
print("Part 2:", result)


h, w, grid = parsed(data["3"])
padL = dict.fromkeys([complex(-1, y) for y in range(h)], ".")
padD = dict.fromkeys([complex(x, h) for x in range(w)], ".")
padR = dict.fromkeys([complex(w, y) for y in range(h)], ".")
padU = dict.fromkeys([complex(x, -1) for x in range(w)], ".")
gridLD = {**grid, **padL, **padD}
gridUR = {**grid, **padU, **padR}
_, seenLD = bfs(gridLD, target=None, start=-1, dzs=dz8, on=".")
_, seenUR = bfs(gridUR, target=None, start=-1j, dzs=dz8, on=".")
resultLD = sum(sum(grid.get(z + dz) == "#" for dz in dz4) for z in seenLD)
resultUR = sum(sum(grid.get(z + dz) == "#" for dz in dz4) for z in seenUR)
result = min(resultLD, resultUR)
print("Part 3:", result)
