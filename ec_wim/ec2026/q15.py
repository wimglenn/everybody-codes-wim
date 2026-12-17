"""
Lord of the Wings [ 2026 ]
Quest 15: The Explavigation
https://everybody.codes/event/2026/quests/15
"""
import heapq
from collections import Counter
from ecd import data


def parsed(data):
    lines = data.splitlines()
    linesT = list(zip(*lines))
    h = len(lines)
    [w] = {len(x) for x in lines}
    space = set()
    sulphur = set()
    for y, line in enumerate(lines, start=-(h//2)):
        for x, c in enumerate(line):
            z = complex(x, y)
            if c in ".@SE":
                space.add(z)
                if c == "@":
                    sulphur.add(z)
    checkpoints = []
    for i, line in enumerate(linesT):
        counter = Counter(line)
        if counter["#"] == h - 1:
            if checkpoints and checkpoints[-1] == i - 1:
                checkpoints[-1] += 1
            else:
                checkpoints.append(i)
    tunnels = {}
    tunnel_exits = {}
    for x in range(w):
        if x - 1j in space and x not in tunnel_exits:
            z = x
            t = set()
            while z - 1j in space:
                z -= 1j
                t.add(z)
            while z + 1 in space:
                z += 1
                t.add(z)
            while z.imag < -1:
                z += 1j
                t.add(z)
            exit = int(z.real)
            s_up = sulphur & t
            s_down = sulphur & {complex(z.real, -z.imag) for z in t}
            if s_up or s_down:
                tunnels[x] = len(t) + 1, exit, s_up, s_down
            tunnel_exits[exit] = x
            tunnel_exits[x] = exit
    nodes = sorted([*checkpoints, *tunnel_exits])
    graph = {x: [] for x in nodes}
    for n0, n1 in zip(nodes, nodes[1:]):
        graph[n0] += [(n1, 0, n1 - n0, 0)]
        graph[n1] += [(n0, 0, n1 - n0, 0)]
    edges = []
    for tunnel, (d, exit, s_up, s_down) in tunnels.items():
        if s_up:
            graph[tunnel].append((exit, -1, d, len(s_up)))
            graph[exit].append((tunnel, -1, d, len(s_up)))
            edges.append((frozenset([tunnel, exit]), -1, d, len(s_up)))
        if s_down:
            graph[tunnel].append((exit, 1, d, len(s_down)))
            graph[exit].append((tunnel, 1, d, len(s_down)))
            edges.append((frozenset([tunnel, exit]), 1, d, len(s_down)))
    return checkpoints, graph, edges


def dijkstrash(start, target, graph, must_visit):
    pq = [(0, len(must_visit), start, frozenset(), [(start, 0, 0)])]
    seen = set()
    while pq:
        d0, r0, n0, v0, path = heapq.heappop(pq)
        k = n0, v0
        if k in seen:
            continue
        seen.add(k)
        if n0 == target:
            if not r0:
                return d0
        for n1, dy, d, _s in graph[n0]:
            if n1 <= start:
                # not allowed to go back to previous chamber
                continue
            d1 = d0 + d
            if dy:
                edge = frozenset([n0, n1]), dy
                if edge in v0:
                    # already visited this tunnel, don't go again
                    continue
                v1 = v0 | {edge}
                r1 = r0 - 1
            else:
                v1 = v0
                r1 = r0
            heapq.heappush(pq, (d1, r1, n1, v1, path + [(n1, dy, d)]))


checkpoints, graph, edges = parsed(data["1"])
result = 0
for start, target in zip(checkpoints, checkpoints[1:]):
    must_visit = set()
    for e in edges:
        (n0_, n1_), v, _d, _s = e
        if start <= n0_ <= target:
            must_visit.add(e)
    d = dijkstrash(start, target, graph, must_visit)
    result += d
print("Part 1:", result)


checkpoints, graph, edges = parsed(data["2"])
best_sulphur_per_dist = 0
best_edge_index = None
for i, ((n0_, n1_), _dy, d, s) in enumerate(edges):
    if s/d > best_sulphur_per_dist:
        best_sulphur_per_dist = s/d
        best_edge_index = i
(n0_, n1_), _dy, d, s = edges[best_edge_index]
n0_, n1_ = sorted([n0_, n1_])
tunnel_width = n1_ - n0_
result = checkpoints[-1]  # horizontal distance from S to E
loop_distance = d + tunnel_width
laps, r = divmod(2026, s)
if r:
    laps += 1
result += loop_distance * (laps - 1)  # the last lap doesn't need to go all way around
result += d - tunnel_width
print("Part 2:", result)


def search(start, target, graph, sulphur_deficit):
    pq = [(0, sulphur_deficit, start, None)]
    seen = set()
    while pq:
        d0, s0, n0, prev_edge = heapq.heappop(pq)
        k = n0, s0
        if k in seen:
            continue
        seen.add(k)
        if n0 == target:
            if not s0:
                return d0
            continue
        for n1, dy, d, ds in graph[n0]:
            edge = frozenset([n0, n1]), dy
            if edge == prev_edge:
                continue
            d1 = d0 + d
            s1 = s0 - ds
            if s1 >= 0:
                heapq.heappush(pq, (d1, s1, n1, edge))


checkpoints, graph, edges = parsed(data["3"])
# edge tuples: {start_node, end_node}, up/down tunnel, tunnel distance, count of @
# get the two edges with best sulphur per distance, make a loop from them
e1, e2 = heapq.nlargest(2, edges, key=lambda e: e[3]/e[2])
# these edges have the same nodes for my data... *shrug*
if e1[0] != e2[0]:
    raise NotImplementedError
n0, n1 = sorted(e1[0])
s = sulphur_per_cycle = e1[3] + e2[3]
d = distance_per_cycle = e1[2] + e2[2]
N = 2026_2026_2026
laps, r = divmod(N, sulphur_per_cycle)
result = None
for i in range(5):
    dN = laps * distance_per_cycle + e1[2] + checkpoints[-1] - n1
    n = laps * sulphur_per_cycle + e1[3]
    deficit = N - n
    d0 = search(start=0, target=n0, graph=graph, sulphur_deficit=deficit)
    r = d0 + dN
    if result is None or r < result:
        result = r
    laps -= 1
print("Part 3:", result)
