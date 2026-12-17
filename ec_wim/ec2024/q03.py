"""
The Kingdom of Algorithmia [ 2024 ]
Quest 3: Mining Maestro
https://everybody.codes/event/2024/quests/3
"""
from ecd import data

for part, raw in data.items():
    lines = raw.split()
    h = len(lines)
    [w] = {len(x) for x in lines}
    grid = {}
    for y, line in enumerate(lines):
        for x, char in enumerate(line):
            if char == "#":
                grid[complex(x, y)] = 1
    result = len(grid)
    dzs = (0, 1, -1j, -1, 1j)
    if part == "3":  # include diagonals
        dzs += (-1 - 1j, 1 - 1j, 1 + 1j, -1 + 1j)
    while True:
        z_dig = {}
        for z0 in grid:
            vals = {grid.get(z0 + dz, 0) for dz in dzs}
            if len(vals) == 1:
                [n] = vals
                z_dig[z0] = n + 1
        if not z_dig:
            break
        result += len(z_dig)
        grid.update(z_dig)
    print(f"Part {part}: {result}")
