"""
The Song of Ducks and Dragons [ 2025 ]
Quest 2: From Complex to Clarity
https://everybody.codes/event/2025/quests/2
"""
from ecd import data


def parsed(data):
    x, y = map(int, data.split("=")[1].strip("[]").split(","))
    return x, y


def engrave(ax, ay, d=100_000, limit=1_000_000):
    x = y = 0
    for _ in range(100):
        r = x * x - y * y
        i = 2 * x * y
        x = (r // d if r >= 0 else -(-r // d)) + ax
        y = (i // d if i >= 0 else -(-i // d)) + ay
        if not (-limit <= x <= limit and -limit <= y <= limit):
            return 0
    return 1


ax, ay = parsed(data["1"])
x, y = 0, 0
for _ in range(3):
    r = x * x - y * y
    i = 2 * x * y
    x = (r // 10 if r >= 0 else -(-r // 10)) + ax
    y = (i // 10 if i >= 0 else -(-i // 10)) + ay
print("Part 1:", f"[{x},{y}]")

ax, ay = parsed(data["2"])
r2 = range(0, 1001, 10)
print("Part 2:", sum(engrave(ax + x, ay + y) for y in r2 for x in r2))

ax, ay = parsed(data["3"])
r3 = range(1001)
print("Part 3:", sum(engrave(ax + x, ay + y) for y in r3 for x in r3))
