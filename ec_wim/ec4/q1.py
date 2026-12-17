"""
The Digital Atelier [ No. 4 ]
Quest 1: The Recamán Drapery
https://everybody.codes/event/4/quests/1
"""
from ecd import data


def recaman(ns, part="1"):
    if part == "3":
        return recaman3(ns)
    x = 0
    visited = {x}
    for n in ns:
        if x - n not in visited and x - n >= 0:
            x -= n
        else:
            x += n
            if part != "1":
                while x in visited:
                    x += 1
        visited.add(x)
    return x


def any_crossback(x, n, jumps):
    for x0, x1 in jumps:
        if x0 < x - n < x1 < x:
            return True
        if x - n < x0 < x < x1:
            return True


def any_crossforward(x, n, jumps):
    for x0, x1 in jumps:
        if x < x0 < x + n < x1:
            return True


def stuck(x, n, jumps, visited):
    min_x1 = None
    for x0, x1 in jumps:
        if x0 < x < x1:
            if x + n >= x1:
                return True
            if min_x1 is None or x1 < min_x1:
                min_x1 = x1
    if min_x1 is None:
        return False
    for xn in range(x + n, min_x1):
        if xn not in visited and not any(x < x0 < xn < x1 for x0, x1 in jumps):
            return False
    return True


def recaman3(ns):
    x = 0
    visited = {x}
    up = False
    jumps_ud = {up: set(), not up: set()}
    for n in ns:
        jumps = jumps_ud[up]
        if x - n not in visited and x - n >= 0 and not any_crossback(x, n, jumps):
            jumps.add((x - n, x))
            x -= n
        else:
            if stuck(x, n, jumps, visited):
                continue
            while any_crossforward(x, n, jumps) or x + n in visited:
                n += 1
            x0 = x
            x += n
            jumps.add((x0, x))
        visited.add(x)
        up = not up
    return x


for part in "123":
    result = 0
    for line in data[part].splitlines():
        r = recaman(map(int, line.split(",")), part=part)
        result += r
    print(f"Part {part}:", result)
