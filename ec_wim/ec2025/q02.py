"""
The Song of Ducks and Dragons [ 2025 ]
Quest 2: From Complex to Clarity
https://everybody.codes/event/2025/quests/2
"""
import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from ecd import data


def parsed(data):
    x, y = map(int, data.split("=")[1].strip("[]").split(","))
    return x, y


def engrave(ax0, ay0, dxs, dys):
    result = 0
    for dx in dxs:
        for dy in dys:
            ax = ax0 + dx
            ay = ay0 + dy
            x = y = 0
            for _ in range(100):
                r = x * x - y * y
                i = 2 * x * y
                if r >= 0:
                    x = ax + r // 100_000
                else:
                    x = ax - (-r // 100_000)
                if i >= 0:
                    y = ay + i // 100_000
                else:
                    y = ay - (-i // 100_000)
                if not (-1_000_000 <= x <= 1_000_000 and -1_000_000 <= y <= 1_000_000):
                    break
            else:
                result += 1
    return result


def main():
    ax, ay = parsed(data["1"])
    x, y = 0, 0
    for _ in range(3):
        r = x * x - y * y
        i = 2 * x * y
        x = ax + r // 10 if r >= 0 else -(-r // 10)
        y = ay + i // 10 if i >= 0 else -(-i // 10)
    print("Part 1:", f"[{x},{y}]")

    ax, ay = parsed(data["2"])
    dxs = dys = range(0, 1001, 10)
    print("Part 2:", engrave(ax, ay, dxs, dys))

    ax, ay = parsed(data["3"])
    f = partial(engrave, ax, ay, range(1001))
    n = os.cpu_count() or 1
    dys = [range(i, 1001, n) for i in range(n)]
    with ProcessPoolExecutor() as executor:
        result = sum(executor.map(f, dys))
    print("Part 3:", result)


if __name__ == "__main__":
    main()
