"""
Melody Made of Code [ No. 3 ]
Quest 1: Scales, Bags and a Bit of a Mess
https://everybody.codes/event/3/quests/1
"""
from ecd import data


def parsed(data):
    tr = str.maketrans(":rgbsRGBS", " 00001111")
    result = []
    for line in data.splitlines():
        pk, *cols = line.translate(tr).split()
        ns = [int(x, 2) for x in cols]
        result.append((int(pk), *ns))
    return result


result = sum(pk for pk, r, g, b in parsed(data["1"]) if g > r and g > b)
print("Part 1:", result)

ns = parsed(data["2"])
max_shine = max(x[-1] for x in ns)
d = {x[0]: sum(x[1:4]) for x in ns if x[-1] == max_shine}
result = min(d, key=d.get)
print("Part 2:", result)

ns = parsed(data["3"])
matte = {pk for pk, r, g, b, s in ns if s <= 30}
shiny = {pk for pk, r, g, b, s in ns if s >= 33}
r = {pk for pk, r, g, b, s in ns if r > g and r > b}
g = {pk for pk, r, g, b, s in ns if g > r and g > b}
b = {pk for pk, r, g, b, s in ns if b > g and b > r}
groups = [x & y for x in (matte, shiny) for y in (r, g, b)]
result = sum(max(groups, key=len))
print("Part 3:", result)
