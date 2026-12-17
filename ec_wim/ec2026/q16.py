"""
Lord of the Wings [ 2026 ]
Quest 16: The Sortcery
https://everybody.codes/event/2026/quests/16
"""
from collections import deque
from ecd import data


class ReversibleDeque:
    def __init__(self, iterable):
        self.q = deque(iterable)
        self.reversed = False
    def reverse(self):
        self.reversed = not self.reversed
    def pop(self):
        return self.q.popleft() if self.reversed else self.q.pop()
    def popleft(self):
        return self.q.pop() if self.reversed else self.q.popleft()
    def peek(self):
        return self.q[0] if self.reversed else self.q[-1]
    def peekleft(self):
        return self.q[-1] if self.reversed else self.q[0]
    def __len__(self):
        return len(self.q)
    def __bool__(self):
        return bool(self.q)


for part in "123":
    s = data[part]
    n = len(set(s)) - 1
    s *= 10 ** (int(part) - 1)
    q = ReversibleDeque(s)
    c = s[0]
    tail = []
    result = 0
    while n:
        while q and q.peekleft() == c:
            q.popleft()
        while q and q.peek() != c:
            tail.append(q.pop())
        if q:
            result += 1 if part == "1" else len(q)
            q.reverse()
            continue
        n -= 1
        q = ReversibleDeque(reversed(tail))
        c = q.peekleft()
        tail.clear()
    print(f"Part {part}:", result)
