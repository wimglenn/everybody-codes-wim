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
        s = len(n0.left_socket & n1.plug)
        if n0.left is None:
            if s == 2 or (part != "1" and s == 1):
                n0.left = n1
                return []
        s = len(n0.right_socket & n1.plug)
        if n0.right is None:
            if s == 2 or (part != "1" and s == 1):
                n0.right = n1
                return []
    return []


def attach3(root, n1, part="3"):
    skip = set()
    for n0, side in inorder_double(root):
        if n0 in skip:
            continue
        if side == "left":
            s = len(n0.left_socket & n1.plug)
            if n0.left is None and s:
                n0.left = n1
                return []
            elif n0.left_weak and s == 2:
                n1, n0.left = n0.left, n1
                skip = set(inorder(n1))
        if side == "right":
            s = len(n0.right_socket & n1.plug)
            if n0.right is None and s:
                n0.right = n1
                return []
            elif n0.right_weak and s == 2:
                n1, n0.right = n0.right, n1
                skip = set(inorder(n1))
    return [n1]  # n1 takes a lap around root node


def parsed(data, part):
    root, *nodes = [Node.fromline(x) for x in data.splitlines()]
    nodes.reverse()
    while nodes:
        attach = attach3 if part == "3" else attach1
        nodes += attach(root, nodes.pop(), part)
    return root


for part in "123":
    root = parsed(data[part], part)
    result = sum(i * n.pk for i, n in enumerate(inorder(root), start=1))
    print(f"Part {part}:", result)
