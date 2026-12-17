"""
The Entertainment Hub [ No. 2 ]
Quest 2: The Pocket-Money Popper
https://everybody.codes/event/2/quests/2
"""
from ecd import data
from collections import deque


bolts = "RGB"
i = 0
balloons = list(reversed(data["1"]))
while balloons:
    bolt = bolts[i % 3]
    i += 1
    while balloons and balloons[-1] == bolt:
        balloons.pop()
    if balloons:
        balloons.pop()
print("Part 1:", i)


for part in "23":
    f = 100 if part == "2" else 100_000
    balloons = list(data[part] * f)
    m = len(balloons) // 2
    queue = deque(balloons[:m])
    stack = balloons[m:][::-1]
    i = 0
    while queue or stack:
        bolt = bolts[i % 3]
        i += 1
        if bolt == queue.popleft() and len(queue) < len(stack):
            stack.pop()
        if len(queue) < len(stack):
            queue.append(stack.pop())
    print(f"Part {part}:", i)
