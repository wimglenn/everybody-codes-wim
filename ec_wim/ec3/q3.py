from ecd import data


class Node:
    def __init__(self, pk, plug, left_socket, right_socket, data):
        self.pk = pk
        self.plug = plug
        self.left_socket = left_socket
        self.right_socket = right_socket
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

    def __getitem__(self, name):
        if name.startswith(("left", "right")):
            return getattr(self, name)
        raise LookupError(name)

    def __setitem__(self, name, node):
        match name:
            case "left": self.left = node
            case "right": self.right = node
            case _: raise LookupError(name)

    @property
    def left_weak(self):
        if self.left is not None:
            return len(self.left.plug & self.left_socket) == 1

    @property
    def right_weak(self):
        if self.right is not None:
            return len(self.right.plug & self.right_socket) == 1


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


def attach1(root, n1, part):
    for n0 in inorder(root):
        for side in "left", "right":
            s = len(n0[f"{side}_socket"] & n1.plug)
            if n0[side] is None:
                if s == 2 or (part != "1" and s == 1):
                    n0[side] = n1
                    return


def attach3(root, n1, part="3"):
    skip = set()
    while True:
        for n0, side in inorder_double(root):
            if n0 not in skip:
                s = len(n0[f"{side}_socket"] & n1.plug)
                if n0[side] is None and s:
                    n0[side] = n1
                    return
                elif n0[f"{side}_weak"] and s == 2:
                    n1, n0[side] = n0[side], n1
                    skip = set(inorder(n1))
                # n1 takes a lap around root node


def parsed(data, part):
    attach = attach3 if part == "3" else attach1
    root, *nodes = [Node.fromline(x) for x in data.splitlines()]
    nodes.reverse()
    while nodes:
        attach(root, nodes.pop(), part)
    return root


for part in "123":
    root = parsed(data[part], part)
    result = sum(i * n.pk for i, n in enumerate(inorder(root), start=1))
    print(f"Part {part}:", result)
