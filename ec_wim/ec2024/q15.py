"""
The Kingdom of Algorithmia [ 2024 ]
Quest 15: From the Herbalist's Diary
https://everybody.codes/event/2024/quests/15
"""
import string
from collections import defaultdict
from collections import deque
from ecd import data


def parsed(data):
    start = data.index(".")
    zs = set()
    herbs = defaultdict(list)
    for y, line in enumerate(data.splitlines()):
        for x, char in enumerate(line):
            if char != "#":
                z = complex(x, y)
                zs.add(z)
                if char.isupper():
                    herbs[char].append(z)
    dzs = -1, -1j, 1, 1j
    graph = {z: [z + dz for dz in dzs if z + dz in zs] for z in zs}
    return graph, herbs, start


def bfs(graph, herbs, start):
    herb_mask = {h: 1 << i for i, h in enumerate(herbs)}
    herbz = {z: herb_mask[k] for k, zs in herbs.items() for z in zs}
    collect = (1 << len(herbs)) - 1
    q = deque([(0, start, 0)])
    seen = {(0, start)}
    while q:
        h0, z0, d0 = q.popleft()
        for z1 in graph[z0]:
            if z1 == start and h0 == collect:
                return d0 + 1
            h1 = h0
            if z1 in herbz:
                h1 |= herbz[z1]
            if (h1, z1) not in seen:
                seen.add((h1, z1))
                q.append((h1, z1, d0 + 1))


for part in "12":
    result = bfs(*parsed(data[part]))
    print(f"Part {part}:", result)


_graph, herbs, start = parsed(data["3"])
# herb "K" partitions the graph into 3 chambers, which can be solved independently
K_left, K_right = herbs.pop("K")
herbs["K_left"] = [K_left]
herbs["K_right"] = [K_right]
_E, start_left = herbs.pop("E")
start_right, _R = herbs.pop("R")
data = data["3"].replace("E..K", ".#..").replace("K..R", "..#.")  # close off verticals
data = data.replace("K", "#").replace("R", "#")  # other "E" and "R" are time-wasters
graph, _herbs, _start = parsed(data)
herb3 = {"left": set(), "center": set(), "right": set()}
for h, zs in herbs.items():
    if all(z.real <= start_left.real for z in zs):
        herb3["left"].add(h)
    elif all(z.real >= start_right.real for z in zs):
        herb3["right"].add(h)
    else:
        herb3["center"].add(h)
starts = start_left, start, start_right
result = 0
for h, s in zip(herb3.values(), starts):
    hs = {k: herbs[k] for k in h}
    result += bfs(graph, hs, s) + 4
print("Part 3:", result)
