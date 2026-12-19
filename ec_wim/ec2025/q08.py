"""
The Song of Ducks and Dragons [ 2025 ]
Quest 8: The Art of Connection
https://everybody.codes/event/2025/quests/8
"""
from ecd import data

ns = [int(x) for x in data["1"].split(",")]
result = sum(2 * abs(y - x) == 32 for x, y in zip(ns, ns[1:]))
print("Part 1:", result)


def rect(C, x0, x1, y0, y1):
    return C[x1][y1] - C[x0 - 1][y1] - C[x1][y0 - 1] + C[x0 - 1][y0 - 1]


def cuts(data):
    pairs = [(j + 1, i + 1) for i in range(256) for j in range(i)]
    ns = [int(x) for x in data.split(",")]
    d = dict.fromkeys(pairs, 0)
    for x, y in zip(ns, ns[1:]):
        if x > y:
            x, y = y, x
        d[x, y] += 1
    n = 256
    C = [[0] * (n + 1) for _ in range(n + 1)]
    # C[i][j] = number of strings with one end <= i and the other end <= j
    for (x, y), c in d.items():
        C[x][y] += c
        C[y][x] += c
    for i in range(1, n + 1):
        for j in range(1, n + 1):
            C[i][j] += C[i - 1][j] + C[i][j - 1] - C[i - 1][j - 1]
    result = {}
    for a, b in pairs:
        result[a, b] = rect(C, a + 1, b - 1, 1, a - 1)
        result[a, b] += rect(C, a + 1, b - 1, b + 1, n)
    return d, result


d, c = cuts(data["2"])
print("Part 2:", sum(d[p] * c[p] for p in d) // 2)

d, c = cuts(data["3"])
print("Part 3:", max(d[p] + c[p] for p in d))
