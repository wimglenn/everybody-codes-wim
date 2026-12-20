"""
Lord of the Wings [ 2026 ]
Quest 5: The Cartograffity
https://everybody.codes/event/2026/quests/5
"""
from ecd import data
from collections import Counter


DZ = -1-1j, -1j, 1-1j, -1, 1, -1+1j, 1j, 1+1j


def parsed(data):
    d = {}
    lines = data.splitlines()
    h = len(lines)
    [w] = {len(x) for x in lines}
    for y, line in enumerate(lines):
        for x, val in enumerate(line):
            z = complex(x, y)
            d[z] = val
    mid = complex(w//2, h//2)
    d[mid] = "#"
    return d


def evolve1(d):
    work = [z for z, v in d.items() if v != "#"]
    while work:
        z = work.pop()
        if d[z] == "#":
            continue
        c = Counter(d.get(z + dz) for dz in DZ)
        if c["#"] >= 1 and c["#"] + c["1"] >= 5:
            d[z] = "#"
            work += [z + dz for dz in DZ if d.get(z + dz, "#") != "#"]


def evolve2(d):
    work = [z for z, v in d.items() if v == "#"]
    while work:
        z = work.pop()
        if d[z] != "#":
            continue
        sand = sum(d.get(z + dz, "=") == "=" for dz in DZ)
        if sand >= 5:
            d[z] = "="
            work += [z + dz for dz in DZ if d.get(z + dz) == "#"]


def init_water(d):
    for z, val in d.items():
        if val in "01":
            d[z] = "."


def init_sand(d):
    update = {}
    for z, val in d.items():
        if val == "#":
            c = Counter(d.get(z + dz, ".") for dz in DZ)
            if c["."]:
                update[z] = "="
    d.update(update)


def init_tree(d):
    exclude = {-2-2j, 2-2j, 0, -2+2j, 2+2j}
    dzs = [complex(x, y) for x in range(-2, 3) for y in range(-2, 3)]
    dzs = [z for z in dzs if z not in exclude]
    for z, val in d.items():
        if val == "#":
            c = Counter(d.get(z + dz, ".") for dz in dzs)
            if c["#"] + c["@"] == len(dzs):
                d[z] = "@"


def tree_grow(d):
    update = {}
    for z, val in d.items():
        if val == "#":
            c = Counter(d.get(z + dz, ".") for dz in DZ)
            if c["@"] >= 4 and not c["="]:
                update[z] = "@"
    d.update(update)


for part in "123":
    d = parsed(data[part])
    evolve1(d)
    init_water(d)
    result = sum(v == "#" for v in d.values())
    if part == "1":
        print("Part 1:", result)
        continue

    init_sand(d)
    evolve2(d)
    result = sum(v == "=" for v in d.values())
    if part == "2":
        print("Part 2:", result)
        continue

    init_tree(d)
    tree_grow(d)
    tree_grow(d)
    result = sum(v == "@" for v in d.values())
    print("Part 3:", result)
