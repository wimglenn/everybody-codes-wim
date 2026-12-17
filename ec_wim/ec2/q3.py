"""
The Entertainment Hub [ No. 2 ]
Quest 3: The Dice that Never Lie (Unless I Tell Them To)
https://everybody.codes/event/2/quests/3
"""
from ecd import data


class Die:
    def __init__(self, pk, faces, seed):
        self.pk = pk
        self.faces = faces
        self.seed = seed
        self.pulse = seed
        self.i = 0
        self.roll_number = 0

    @classmethod
    def fromline(cls, line):
        pk, faces, seed = line.split()
        faces = [int(x) for x in faces.split("=")[1][1:-1].split(",")]
        seed = int(seed.split("=")[1])
        return cls(pk.rstrip(":"), faces, seed)

    def __iter__(self):
        while True:
            self.roll_number += 1
            spin = self.roll_number * self.pulse
            self.i += spin
            yield self.faces[self.i % len(self.faces)]
            self.pulse = (self.pulse + spin) % self.seed + 1 + self.roll_number + self.seed


dice = [Die.fromline(x) for x in data["1"].splitlines()]
iters = [iter(d) for d in dice]
result = total = 0
while total < 10_000:
    pts = [next(x) for x in iters]
    total += sum(pts)
    result += 1
print("Part 1:", result)


dice_raw, track_raw = data["2"].split("\n\n")
dice = [Die.fromline(x) for x in dice_raw.splitlines()]
track = [int(x) for x in track_raw]
results = []
for die in dice:
    it = iter(die)
    all(x in it for x in iter(track))
    results.append((die.roll_number, die.pk))
results.sort()
result = ",".join(x for _, x in results)
print("Part 2:", result)


def propagate(grid, path, max_dead=20):
    dzs = -1, -1j, 1, 1j, 0
    i = 0
    zs0 = {z for z, n in grid.items() if n == path[0]}
    seen = set(zs0)
    dead = 0
    while True:
        len_before = len(seen)
        i += 1
        n = path[i]
        zs1 = {z0 + dz for z0 in zs0 for dz in dzs if grid.get(z0 + dz) == n}
        seen.update(zs1)
        len_after = len(seen)
        added = len_after - len_before
        if not added:
            dead += 1
            if dead > max_dead:
                # hackish- if we got 20 consecutive iterations without propagating
                # any new nodes, assume this path is exhausted
                break
        else:
            # if we saw a new node, reset the dead counter
            dead = 0
        zs0 = zs1
    return seen


dice_raw, grid_raw = data["3"].split("\n\n")
grid = {}
for y, row in enumerate(grid_raw.splitlines()):
    for x, n in enumerate(row):
        z = complex(x, y)
        grid[z] = int(n)
paths = []
for line in dice_raw.splitlines():
    die = Die.fromline(line)
    itd = iter(die)
    paths.append([next(itd) for _ in grid])
result = set()
for path in paths:
    zs = propagate(grid, path)
    result.update(zs)
print("Part 3:", len(result))
