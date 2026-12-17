"""
The Digital Atelier [ No. 4 ]
Quest 2: Sir Sierpiński's Sparkballs
https://everybody.codes/event/4/quests/2
"""
from ecd import data


def parsed(data):
    lines = data.replace("[", "").replace("]", "").split()
    s, a, b, c, moves = [x.split("=")[1] for x in lines]
    sx, sy = map(int, s.split(","))
    ax, ay = map(int, a.split(","))
    bx, by = map(int, b.split(","))
    cx, cy = map(int, c.split(","))
    return sx, sy, ax, ay, bx, by, cx, cy, moves


def illuminated(x, y, ax, ay, bx, by, cx, cy, moves):
    result = {(x, y)}
    for move in moves:
        match move:
            case "A":
                x += (ax - x)/2
                y += (ay - y)/2
            case "B":
                x += (bx - x)/2
                y += (by - y)/2
            case "C":
                x += (cx - x)/2
                y += (cy - y)/2
        x, y = int(x), int(y)
        result.add((x, y))
    return result


def firefly(sky):
    fireflies = set()
    for x, y in sky:
        fireflies.add((x + 1, y))
        fireflies.add((x - 1, y))
        fireflies.add((x, y + 1))
        fireflies.add((x, y - 1))
    return fireflies - sky


sky = illuminated(*parsed(data["1"]))
print("Part 1:", len(sky))

sky = illuminated(*parsed(data["2"]))
print("Part 2:", len(firefly(sky)))

sx, sy, ax, ay, bx, by, cx, cy, _moves = parsed(data["3"] + "\nMOVES=")
seen = set()
stack = [(sx, sy)]
while stack:
    x0, y0 = stack.pop()
    if (x0, y0) not in seen:
        seen.add((x0, y0))
        for dx, dy in [(ax, ay), (bx, by), (cx, cy)]:
            x1 = int(x0 + (dx - x0)/2)
            y1 = int(y0 + (dy - y0)/2)
            stack.append((x1, y1))
print("Part 3:", len(firefly(seen)))
