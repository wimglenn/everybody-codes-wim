"""
The Digital Atelier [ No. 4 ]
Quest 3: Hitomezashi Sashiko Floorplan
https://everybody.codes/event/4/quests/3
"""
from ecd import data


def parsed(data):
    w, h, horizontal, vertical = [x.split("=")[1] for x in data.split()]
    w = int(w)
    h = int(h)
    horizontal = [int(x) for x in horizontal]
    vertical = [int(x) for x in vertical]
    return w, h, horizontal, vertical


def grid(w, h, horizontal, vertical):
    row01 = [i % 2 for i in range(w + 1)]
    row10 = [i % 2 for i in range(1, w + 2)]
    col01 = [i % 2 for i in range(h + 1)]
    col10 = [i % 2 for i in range(1, h + 2)]
    Y = []
    for i in range(h + 1):
        on = horizontal[i % len(horizontal)]
        Y.append(row01 if on else row10)
    X = []
    for i in range(w + 1):
        on = vertical[i % len(vertical)]
        X.append(col01 if on else col10)
    X = [list(x) for x in zip(*X)]  # transpose
    return X, Y


def groups(w, h, X, Y):
    result = [0, 0]
    top_count = 0
    for i in range(h):
        top_count += Y[i][1]
        left_count = 0
        for j in range(w):
            left_count += X[i][j]
            count = sum([X[i][j], Y[i][j], X[i][j + 1], Y[i + 1][j]])
            c = left_count + top_count
            result[c % 2] += count == 4
    return result


def groups3(w, h, X, Y, w0, h0, qh, qv):
    result = [0, 0]
    top_count = 0
    for i in range(h):
        top_count += Y[i][1]
        left_count = 0
        for j in range(w):
            left_count += X[i][j]
            count = sum([X[i][j], Y[i][j], X[i][j + 1], Y[i + 1][j]])
            if count != 4:
                continue
            f = 1
            if i < h0:
                f *= qv
            if j < w0:
                f *= qh
            c = left_count + top_count
            result[c % 2] += f
    return result


w, h, horizontal, vertical = parsed(data["1"])
X, Y = grid(w, h, horizontal, vertical)
result = sum(groups(w, h, X, Y))
print("Part 1:", result)

w, h, horizontal, vertical = parsed(data["2"])
X, Y = grid(w, h, horizontal, vertical)
result = max(groups(w, h, X, Y))
print("Part 2:", result)

w, h, horizontal, vertical = parsed(data["3"])
x0 = 2 * len(vertical)  # period of x-axis
y0 = 2 * len(horizontal)  # period of y-axis
qx, rx = divmod(w, x0)
qy, ry = divmod(h, y0)
X, Y = grid(x0 + rx, y0 + ry, horizontal, vertical)
result = max(groups3(x0 + rx, y0 + ry, X, Y, x0, y0, qx, qy))
print("Part 3:", result)
