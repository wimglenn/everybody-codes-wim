"""
Lord of the Wings [ 2026 ]
Quest 15: The Explavigation
https://everybody.codes/event/2026/quests/15
"""
import heapq
from ecd import data


def parsed(data):
    W = data.index("\n") + 1  # row stride, including the newline
    LEFT, RIGHT, UP, DOWN = -1, 1, -W, W
    start, end = data.index("S"), data.index("E")
    nodes, tunnels = [start], {}
    for x in range(start + 1, end):
        if data[x + UP] == "#":
            continue
        nodes.append(x)
        if x in tunnels:
            continue
        # walk the lower tunnel, mirroring each cell for the upper one
        p, step, y, d, s_up, s_down = x, DOWN, 0, 0, 0, 0
        while not (step == UP and y == 0):
            if step == DOWN and data[p + DOWN] == "#":
                step = RIGHT
            elif step == RIGHT and data[p + RIGHT] == "#":
                step = UP
            p += step
            y += (step == DOWN) - (step == UP)  # rows below the axis
            d += 1
            s_down += data[p] == "@"
            s_up += data[p - 2 * y * W] == "@"
        tunnels[x] = p, d, s_up, s_down
        tunnels[p] = x, d, s_up, s_down
    nodes.append(end)
    graph = {n: [] for n in nodes}
    for n0, n1 in zip(nodes, nodes[1:]):
        graph[n0].append((n1, RIGHT, n1 - n0, 0))
        graph[n1].append((n0, LEFT, n1 - n0, 0))
    for n0, (n1, d, s_up, s_down) in tunnels.items():
        graph[n0] += [(n1, UP, d, s_up), (n1, DOWN, d, s_down)]
    return graph


def dijkstrash(graph, s_deficit, *, once=False, exact=False, via=None):
    start = next(iter(graph))
    target = next(reversed(graph))
    pq = [(0, s_deficit, start, 1, frozenset(), via is None)]
    seen = set()
    while pq:
        d0, s0, n0, dy0, used0, ok0 = heapq.heappop(pq)
        if not s0 and ok0 and n0 == target:
            return d0
        k = n0, dy0, s0, used0, ok0
        if k in seen:
            continue
        seen.add(k)
        for n1, dy, d, s in graph[n0]:
            if dy0 + dy == 0:
                continue  # no backtracking allowed
            if exact and s > s0:
                continue  # part 3 - would overshoot
            used1 = used0
            if once:
                edge = (*sorted((n0, n1)), dy)
                if edge in used0:
                    continue
                if s:
                    used1 = used0 | {edge}
            d1 = d0 + d
            s1 = max(0, s0 - s)
            dy1 = dy if abs(dy) == 1 else -dy  # tunnels flip heading
            ok1 = ok0 or n1 == via
            heapq.heappush(pq, (d1, s1, n1, dy1, used1, ok1))


graph = parsed(data["1"])
result = dijkstrash(graph, data["1"].count("@"), once=True)
print("Part 1:", result)

graph = parsed(data["2"])
result = dijkstrash(graph, 2026)
print("Part 2:", result)

graph = parsed(data["3"])
best_loop = 0, 0, 0, 0
for n0, n1s in graph.items():
    n1t = [x for x in n1s if abs(x[1]) != 1]
    if n1t:
        [(n1, _, d1, s1), (n2, _, d2, s2)] = n1t
        if n0 < n1:
            s = s1 + s2
            loop_dist = d1 + d2
            loop = s/loop_dist, n0, loop_dist, s
            if loop > best_loop:
                best_loop = loop
_s_rate, entry, d, s = best_loop
# it doesn't really matter if you undershoot n_cycles because the remainder path
# can always take the cycle again, but you mustn't overshoot it!
n_cycles = 2026_2026_2026 // s - 5
result = n_cycles * d  # total distance in the loop
s_deficit = 2026_2026_2026 - n_cycles * s
result += dijkstrash(graph, s_deficit, exact=True, via=entry)
print("Part 3:", result)
