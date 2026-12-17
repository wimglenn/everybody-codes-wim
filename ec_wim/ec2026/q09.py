"""
Lord of the Wings [ 2026 ]
Quest 9: The Sulphurprise
https://everybody.codes/event/2026/quests/9
"""
from ecd import data
from collections import Counter


result = 0
for line in data["1"].splitlines():
    _, growth, limit = line.split(", ")
    growth = int(growth.split("=")[1])
    limit = int(limit.split("=")[1])
    t = size = n_splits = 0
    parts = Counter({0: 1})
    while size < limit:
        parts = Counter({k + 1: v for k, v in parts.items()})
        if growth in parts:
            n_split = parts.pop(growth)
            n_splits += n_split
            parts[1] += n_split
            parts[growth//2] += 2 * n_split
        size = sum(k * v for k, v in parts.items()) + n_splits
        t += 1
    result += t

print("Part 1:", result)


for part in "23":
    result = 0
    for line in data[part].splitlines():
        _, growth, limit = line.split(", ")
        growth = int(growth.split("=")[1])
        limit = int(limit.split("=")[1])
        t = n_splits = 0
        parts = Counter({0: 1})
        while n_splits + 1 < limit:
            t_inc = growth - max(parts)
            parts = Counter({k + t_inc: v for k, v in parts.items()})
            n_split = parts.pop(growth)
            n_splits += n_split
            parts[1] += n_split
            parts[growth//2] += 2 * n_split
            t += t_inc
        result += max(1, t)

    print(f"Part {part}:", result)
