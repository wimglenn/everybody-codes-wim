"""
Melody Made of Code [ No. 3 ]
Quest 3: Plug and Play
https://everybody.codes/event/3/quests/3
"""
from ecd import data


class Node:
    def __init__(self, pk, plug, left_socket, right_socket, data):
        self.pk = pk
        self.plug = plug
        self.socket = {"left": left_socket, "right": right_socket}
        self.data = data
        self.left = None
        self.right = None

    @classmethod
    def fromline(cls, txt):
        parts = txt.split(", ")
        pk = int(parts[0].split("=")[1])
        plug = frozenset(parts[1].split("=")[1].split())
        left_socket = frozenset(parts[2].split("=")[1].split())
        right_socket = frozenset(parts[3].split("=")[1].split())
        data = parts[4].split("=")[1]
        return cls(pk, plug, left_socket, right_socket, data)

    def weak(self, side):
        other = getattr(self, side)
        socket = self.socket[side]
        if other is not None:
            return len(other.plug & socket) == 1


def inorder(n):
    stack = []
    result = []
    while n is not None or stack:
        while n is not None:
            stack.append(n)
            n = n.left
        n = stack.pop()
        result.append(n)
        n = n.right
    return result


def inorder_double(n):
    stack = []
    result = []
    while n is not None or stack:
        while n is not None:
            result.append((n, "left"))
            stack.append(n)
            n = n.left
        n = stack.pop()
        result.append((n, "right"))
        n = n.right
    return result


def attach(root, n1, part):
    skip = set()
    while True:
        if part == "3":
            slots = inorder_double(root)
        else:
            slots = ((n0, side) for n0 in inorder(root) for side in ("left", "right"))
        for n0, side in slots:
            if n0 in skip:
                continue
            s = len(n0.socket[side] & n1.plug)
            if getattr(n0, side) is None and (s == 2 if part == "1" else s):
                setattr(n0, side, n1)
                return
            elif part == "3" and n0.weak(side) and s == 2:
                n1, vars(n0)[side] = vars(n0)[side], n1
                skip = set(inorder(n1))
                # n1 takes a lap around root node


def parsed(data, part):
    root, *nodes = [Node.fromline(x) for x in data.splitlines()]
    nodes.reverse()
    while nodes:
        attach(root, nodes.pop(), part=part)
    return root


for part in "123":
    root = parsed(data[part], part)
    result = sum(i * n.pk for i, n in enumerate(inorder(root), start=1))
    print(f"Part {part}:", result)
