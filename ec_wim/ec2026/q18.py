"""
Lord of the Wings [ 2026 ]
Quest 18: The Keyometry
https://everybody.codes/event/2026/quests/18
"""
from ecd import data


def parsed(data):
    xs = []
    ys = []
    for line in data.splitlines():
        x, y, *w = line.split()
        xs.append(int(x.split("=")[1]))
        ys.append(int(y.split("=")[1]))
        if w:
            w = int(w[0].split("=")[1])
            if w > 1:
                xs.append(xs[-1] + w - 1)
                ys.append(ys[-1])
    return xs, ys


def material(xs, ys):
    my = max(ys)
    i_my = [i for i, y in enumerate(ys) if y == my]
    top = []
    for i, y in enumerate(ys):
        if not top:
            top.append(y)
        else:
            top.append(max(top[-1], y))
        if i == i_my[-1]:
            break
    tail = []
    for i, y in enumerate(reversed(ys)):
        if len(ys) - 1 - i == i_my[-1]:
            break
        if not tail:
            tail.append(y)
        else:
            tail.append(max(tail[-1], y))
    top += reversed(tail)
    result = sum(top)
    for i in range(1, len(top)):
        x0 = xs[i - 1]
        x1 = xs[i]
        h0 = top[i - 1]
        h1 = top[i]
        h = min(h0, h1)
        result += h * (x1 - x0 - 1)
    return result


for part in "123":
    xs, ys = parsed(data[part])
    result = material(xs, ys)
    print(f"Part {part}:", result)
