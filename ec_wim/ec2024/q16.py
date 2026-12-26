"""
The Kingdom of Algorithmia [ 2024 ]
Quest 16: Cat Grin of Fortune
https://everybody.codes/event/2024/quests/16
"""
from collections import Counter
from functools import cache
from ecd import data


def parsed(data, part="1"):
    ns, rolls = data.split("\n\n")
    ns = [int(n) for n in ns.split(",")]
    stacks = [[] for _ in ns]
    for line in rolls.splitlines():
        for i, stack in enumerate(stacks):
            glyph = line[4*i:4*i+4].strip()
            if part != "1":
                glyph = glyph[::2]
            if glyph:
                stack.append(glyph)
    return ns, stacks


def roll(ii, ns, stacks, offset=0):
    return tuple((ii[i] + n + offset) % len(s) for i, (n, s) in enumerate(zip(ns, stacks)))


ns, stacks = parsed(data["1"])
ii = (0,) * len(ns)
for _ in range(100):
    ii = roll(ii, ns, stacks)
result = " ".join([stack[i] for i, stack in zip(ii, stacks)])
print("Part 1:", result)


def score(ii, stacks):
    counter = Counter([x for i, s in zip(ii, stacks) for x in s[i]])
    win = sum([c - 2 for c in counter.values() if c > 2])
    return win


ns, stacks = parsed(data["2"], part="2")
ii = ii0 = (0,) * len(ns)
p = 0
coins = []
result = None
while not result:
    ii = roll(ii, ns, stacks)
    p += 1
    coins.append(score(ii, stacks))
    if coins and ii == ii0:
        q, r = divmod(2024_2024_2024 - p, p)
        result = sum(coins) * (q + 1) + sum(coins[:r])
print("Part 2:", result)


@cache
def max_min(pulls_remaining, ii0):
    """
    Return (max, min) coins still winnable with `pulls_remaining`
    and the wheels at positions `ii0`.
    """
    if not pulls_remaining:  # gotta be in it to win it
        return 0, 0
    max_coins = min_coins = None
    for offset in -1, 0, 1:
        ii1 = roll(ii0, ns, stacks, offset)
        c = score(ii1, stacks)
        hi, lo = max_min(pulls_remaining - 1, ii1)
        if max_coins is None or c + hi > max_coins:
            max_coins = c + hi
        if min_coins is None or c + lo < min_coins:
            min_coins = c + lo
    return max_coins, min_coins


ns, stacks = parsed(data["3"], part="3")
max_coins, min_coins = max_min(pulls_remaining=256, ii0=(0,) * len(stacks))
print(f"Part 3: {max_coins} {min_coins}")
