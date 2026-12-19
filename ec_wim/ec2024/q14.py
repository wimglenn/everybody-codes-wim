"""
The Kingdom of Algorithmia [ 2024 ]
Quest 14: The House of Palms
https://everybody.codes/event/2024/quests/14
"""
from collections import deque
from ecd import data


class Vector3:
    def __init__(self, x=0, y=0, z=0):
        self.x = x
        self.y = y
        self.z = z

    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __neg__(self):
        return Vector3(-self.x, -self.y, -self.z)

    def __hash__(self):
        return hash((self.x, self.y, self.z))

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y and self.z == other.z

    def __repr__(self):
        return f"Vector3({self.x}, {self.y}, {self.z})"


F = Vector3(x=1)
R = Vector3(y=1)
U = Vector3(z=1)
unit_vectors = dict(zip("UDRLFB", [U, -U, R, -R, F, -F]))


def grow(line):
    v = Vector3()
    seen = set()
    for step in line.split(","):
        u = unit_vectors[step[0]]
        for _ in range(int(step[1:])):
            v += u
            seen.add(v)
    return seen


seen = grow(data["1"])
print("Part 1:", max(x.z for x in seen))

seen = set()
for line in data["2"].splitlines():
    seen.update(grow(line))
print("Part 2:", len(seen))


def bfs(vs, start):
    q = deque([(start, 0)])
    d = {start: 0}
    while q:
        v0, d0 = q.popleft()
        for dv in unit_vectors.values():
            v1 = v0 + dv
            d1 = d0 + 1
            if v1 not in d and v1 in vs:
                d[v1] = d1
                q.append((v1, d1))
    return d


v = Vector3()
seen = set()
leaf = set()
for line in data["3"].splitlines():
    v = Vector3()
    for step in line.split(","):
        u = unit_vectors[step[0]]
        for _ in range(int(step[1:])):
            v += u
            seen.add(v)
    leaf.add(v)
trunk = {x for x in seen if x.x == 0 and x.y == 0}
min_murkiness = None
for t in trunk:
    dist = bfs(vs=seen, start=t)
    murkiness = sum(dist[x] for x in leaf)
    if min_murkiness is None or murkiness < min_murkiness:
        min_murkiness = murkiness
print("Part 3:", min_murkiness)
