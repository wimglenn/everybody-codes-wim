"""
Lord of the Wings [ 2026 ]
Quest 15: The Explavigation
https://everybody.codes/event/2026/quests/15
"""
import heapq
from ecd import data


def parse_tunnel(lines, x):
    s_up = s_down = d = 0
    y = 0
    while lines[y + 1][x] != "#":
        y += 1
        d += 1
        s_up += lines[-y][x] == "@"
        s_down += lines[y][x] == "@"
    while lines[y][x + 1] != "#":
        x += 1
        d += 1
        s_up += lines[-y][x] == "@"
        s_down += lines[y][x] == "@"
    while y:
        y -= 1
        d += 1
        s_up += lines[-y][x] == "@"
        s_down += lines[y][x] == "@"
    return x, d, s_up, s_down


LEFT, RIGHT, UP, DOWN = range(4)


def parsed(data):
    lines = data.splitlines()
    lines = {i - len(lines) // 2: line for i, line in enumerate(lines)}
    x = 0
    nodes = [x]
    tunnels = {}
    while lines[0][x] != "E":
        x += 1
        if lines[-1][x] != "#":
            nodes.append(x)
            if x not in tunnels:
                x_out, d, s_up, s_down = parse_tunnel(lines, x)
                tunnels[x] = x_out, d, s_up, s_down
                tunnels[x_out] = x, d, s_up, s_down
    nodes.append(x)
    graph = {x: [] for x in nodes}
    for n0, n1 in zip(nodes, nodes[1:]):
        graph[n0] += [(n1, RIGHT, n1 - n0, 0)]
        graph[n1] += [(n0, LEFT, n1 - n0, 0)]
    for n0, (n1, d, s_up, s_down) in tunnels.items():
        graph[n0] += [(n1, UP, d, s_up), (n1, DOWN, d, s_down)]
    return graph


def dijkstrash1(graph, target, s_remaining, start=0, dy0=RIGHT):
    pq = [(0, s_remaining, start, dy0, frozenset())]
    seen = set()
    while pq:
        d0, s0, n0, dy0, visited0 = heapq.heappop(pq)
        k = n0, dy0, s0, visited0
        if not s0 and n0 == target:
            return d0
        if k not in seen:
            seen.add(k)
            for n1, dy1, d, s in graph[n0]:
                edge = (*sorted((n0, n1)), dy1)
                s1 = s0
                visited1 = visited0
                if edge in visited0:
                    continue
                elif s:
                    s1 -= s
                    visited1 |= {edge}
                if (dy0, dy1) == (LEFT, RIGHT) or (dy0, dy1) == (RIGHT, LEFT):
                    continue  # no backtracking allowed
                if dy0 == dy1 == UP or dy0 == dy1 == DOWN:
                    continue  # can't turn back into same tunnel
                d1 = d0 + d
                heapq.heappush(pq, (d1, s1, n1, dy1, visited1))


graph = parsed(data["1"])
target = next(reversed(graph))
sulphur = data["1"].count("@")
result = seen = dijkstrash1(graph, target, sulphur)
print("Part 1:", result)


def dijkstrash2(graph, target, s_remaining=2026, start=0, dy0=RIGHT):
    pq = [(0, s_remaining, start, dy0)]
    seen = set()
    while pq:
        d0, s0, n0, dy0 = heapq.heappop(pq)
        k = n0, dy0, s0
        if not s0 and n0 == target:
            return d0
        if k not in seen:
            seen.add(k)
            for n1, dy1, d, s in graph[n0]:
                if (dy0, dy1) == (LEFT, RIGHT) or (dy0, dy1) == (RIGHT, LEFT):
                    continue  # no backtracking allowed
                if dy0 == dy1 == UP or dy0 == dy1 == DOWN:
                    continue  # can't turn back into same tunnel
                d1 = d0 + d
                s1 = max(0, s0 - s)
                heapq.heappush(pq, (d1, s1, n1, dy1))


graph = parsed(data["2"])
target = next(reversed(graph))
result = dijkstrash2(graph, target)
print("Part 2:", result)


graph = parsed(data["3"])
target = next(reversed(graph))
best_rate = 0  # sulphur per unit distance
best_loop = None
for n0, n1s in graph.items():
    n1t = [x for x in n1s if x[1] == UP or x[1] == DOWN]
    if not n1t:
        continue
    [(n1, _, d1, s1), (n2, _, d2, s2)] = n1t
    if n1 < n0:
        continue
    loop_dist = d1 + d2
    s = s1 + s2
    loop_rate = s / loop_dist
    if loop_rate > best_rate:
        best_rate = loop_rate
        best_loop = n0, loop_dist, s


def dijkstrash3(graph, target, s_remaining, must_visit, start=0, dy0=RIGHT):
    pq = [(0, s_remaining, start, dy0, False)]
    seen = set()
    while pq:
        d0, s0, n0, dy0, ok0 = heapq.heappop(pq)
        k = n0, dy0, s0
        if s0 < 0:
            continue
        if not s0 and ok0 and n0 == target:
            return d0
        if k not in seen:
            seen.add(k)
            for n1, dy1, d, s in graph[n0]:
                if (dy0, dy1) == (LEFT, RIGHT) or (dy0, dy1) == (RIGHT, LEFT):
                    continue  # no backtracking allowed
                if dy0 == dy1 == UP or dy0 == dy1 == DOWN:
                    continue  # can't turn back into same tunnel
                d1 = d0 + d
                s1 = s0 - s
                # acceptable paths must pass through the loop entry point
                ok1 = ok0 or (n1 == must_visit)
                heapq.heappush(pq, (d1, s1, n1, dy1, ok1))


entry, d, s = best_loop
q, r = divmod(2026_2026_2026, s)
result = None
for n_cycles in range(q - 5, q + 1):
    dist_in_loop = n_cycles * d
    sulphur_in_loop = n_cycles * s
    s_deficit = 2026_2026_2026 - sulphur_in_loop
    dist_remainder = dijkstrash3(graph, target, s_deficit, must_visit=entry)
    if dist_remainder is not None:
        dist = dist_in_loop + dist_remainder
        if result is None or dist < result:
            result = dist
            best_n_cycles = n_cycles
print("Part 3:", result)
