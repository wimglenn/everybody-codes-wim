"""
The Kingdom of Algorithmia [ 2024 ]
Quest 20: Gliding Finale
https://everybody.codes/event/2024/quests/20
"""
from ecd import data


def parsed(data):
    w = data.index("\n")
    data = data.replace("\n", "")
    goals = {}
    # {position, direction: position, direction, altitude change}
    graph = {}
    dx = -1, 1, -w, w
    for x0, char in enumerate(data):
        if char != "#":
            if char not in "-+.":
                goals[char] = x0
            for dx0 in dx:
                graph[x0, dx0] = []
                for dx1 in dx:
                    if dx0 + dx1:
                        x1 = x0 + dx1
                        if 0 <= x1 < len(data):
                            v1 = data[x1]
                            if v1 != "#":
                                dh = 1 if v1 == "+" else -2 if v1 == "-" else -1
                                graph[x0, dx0].append((x1, dx1, dh))
    return w, graph, goals


w, graph, goals = parsed(data["1"])
f0 = {(goals["S"], w): 1000}  # {position, direction: altitude}
for _ in range(100):
    f1 = {}
    for s, h0 in f0.items():
        for x1, dx1, dh in graph[s]:
            h1 = h0 + dh
            if h1 >= f1.get((x1, dx1), h1):
                f1[x1, dx1] = h1
    f0 = f1
result = max(f0.values())
print("Part 1:", result)


def bfs(w, graph, goals):
    targets = [goals[x] for x in "ABCS"]
    f0 = {(goals["S"], w, 0): 0}  # {position, direction, checkpoint: altitude}
    t = 0
    while True:
        t += 1
        f1 = {}
        for (x0, dx0, t0), h0 in f0.items():
            for x1, dx1, dh in graph[x0, dx0]:
                h1 = h0 + dh
                t1 = t0
                if x1 == targets[t0]:
                    t1 += 1
                    if t1 == 4 and h1 >= 0:
                        return t
                if h1 >= f1.get((x1, dx1, t1), h1):
                    f1[x1, dx1, t1] = h1
        f0 = f1


result = bfs(*parsed(data["2"]))
print("Part 2:", result)


S = data["3"].index("S")
w = data["3"].index("\n") - 1
dx = abs(w//2 - S)
h = 384_400  # https://en.wikipedia.org/wiki/Lunar_distance
result = 2 * (h - dx) + dx % 2
print("Part 3:", result)
