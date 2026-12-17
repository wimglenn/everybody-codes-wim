"""
Echoes of Enigmatus [ No. 1 ]
Quest 3: The Conical Snail Clock
https://everybody.codes/event/1/quests/3
"""
from ecd import data
import math


def parsed(data):
    snails = []
    for line in data.splitlines():
        x, y = line.split()
        x = int(x.split("=")[-1])
        y = int(y.split("=")[-1])
        snails.append([y, x + y - 1])
    return snails


def move(snails, t=100):
    for snail in snails:
        y, r = snail
        snail[0] = (y - t - 1) % r + 1


snails = parsed(data["1"])
move(snails)
result = sum(r + 1 - y + 100 * y for y, r in snails)
print("Part 1:", result)

for part in "23":
    snails = parsed(data[part])
    result, t = 0, 1
    for snail in snails:
        while snail[0] != 1:
            move(snails, t=t)
            result += t
        t = math.lcm(t, snail[1])
    print(f"Part {part}:", result)
