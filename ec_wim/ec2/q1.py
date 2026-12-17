"""
The Entertainment Hub [ No. 2 ]
Quest 1: Nail Down Your Luck
https://everybody.codes/event/2/quests/1
"""
import heapq
from ecd import data


def play(slot, path, board):
    h = len(board)
    w = len(board[0])
    direction = iter(path)
    x, y = (slot - 1)*2, 0
    while y < h:
        if board[y][x] == ".":
            dx = 0
        elif x == 0:
            dx = 1
            next(direction)
        elif x == w - 1:
            dx = -1
            next(direction)
        else:
            c = next(direction)
            dx = 1 if c == "R" else -1
        x += dx
        y += 1
    end = x//2 + 1
    coins = max(2 * end - slot, 0)
    return end, coins


def all_plays(path, board):
    w = len(board[0])
    slots = range(1, (w + 3)//2)
    results = []
    for toss_slot in slots:
        final_slot, coins = play(toss_slot, path, board)
        results.append((coins, toss_slot, final_slot))
    results.sort()
    return results


def parsed(data):
    board, paths = data.split("\n\n")
    return board.split(), paths.split()


board, paths = parsed(data["1"])
result = 0
for toss_slot, path in enumerate(paths, start=1):
    final_slot, coins = play(toss_slot, path, board)
    result += coins
print("Part 1:", result)


board, paths = parsed(data["2"])
result = 0
for path in paths:
    coins, toss_slot, final_slot = all_plays(path, board)[-1]
    result += coins
print("Part 2:", result)


def admissible_bound(chosen_paths, occupied_slots, plays):
    result = 0
    for path in plays.keys() - chosen_paths:
        choices = reversed(plays[path])
        result += next(c for c, s, _ in choices if s not in occupied_slots)
    return result


def optimize_coins(plays, f=1):
    pq = [(0, 0, frozenset(), frozenset())]
    seen = set()
    while pq:
        _priority, coins0, slots0, paths0 = heapq.heappop(pq)
        k = coins0, slots0, paths0
        if len(slots0) == len(paths):
            return f * coins0
        if k not in seen:
            seen.add(k)
            for path1 in plays.keys() - paths0:
                for coins, toss_slot, final_slot in plays[path1]:
                    if toss_slot not in slots0:
                        coins1 = coins0 + f * coins
                        slots1 = slots0 | {toss_slot}
                        paths1 = paths0 | {path1}
                        priority = 0 if f == 1 else coins1 - admissible_bound(paths1, slots1, plays)
                        heapq.heappush(pq, (priority, coins1, slots1, paths1))


board, paths = parsed(data["3"])
plays = {x: all_plays(x, board) for x in paths}
min_coins = optimize_coins(plays, f=1)
max_coins = optimize_coins(plays, f=-1)
result = f"{min_coins} {max_coins}"
print("Part 3:", result)
