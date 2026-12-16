from collections import deque
from ecd import data


class Node:
    def __init__(self, rank, symbol, left=None, right=None):
        self.rank = rank
        self.symbol = symbol
        self.left = left
        self.right = right

    @classmethod
    def fromstring(cls, txt):
        rank, symbol = txt.split("=")[-1].strip("[]").split(",")
        return cls(int(rank), symbol)

    def __repr__(self):
        return f"<Node {self.rank} {self.symbol}>"


def attach(root, node):
    if node.rank < root.rank:
        if root.left is None:
            root.left = node
        else:
            attach(root.left, node)
    else:
        if root.right is None:
            root.right = node
        else:
            attach(root.right, node)


def swap(L, R, nodes):
    if part != "3":
        L.left, L.right, R.left, R.right = R.left, R.right, L.left, L.right
    lparent_side = rparent_side = None
    for node in nodes.values():
        if node.left is L:
            lparent_side = node, "left"
        elif node.right is L:
            lparent_side = node, "right"
        elif node.left is R:
            rparent_side = node, "left"
        elif node.right is R:
            rparent_side = node, "right"
    if lparent_side is None and rparent_side is None:
        pass
    else:
        left_parent, left_side  = lparent_side
        right_parent, right_side = rparent_side
        if left_parent is right_parent:
            left_parent.left, left_parent.right = left_parent.right, left_parent.left
        else:
            setattr(left_parent, left_side, R)
            setattr(right_parent, right_side, L)


def parsed(data):
    root_left = None
    root_right = None
    pairs = {}
    nodes = {}
    for line in data.splitlines():
        if line.startswith("SWAP"):
            pk = int(line.split()[-1])
            left, right = pairs[pk]
            swap(left, right, nodes)
            if pk == 1:
                root_left, root_right = root_right, root_left
            continue
        op, pk, left, right = line.split()
        pk = int(pk.split("=")[-1])
        left = Node.fromstring(left)
        right = Node.fromstring(right)
        for node in left, right:
            nodes[node.rank] = node
        pairs[pk] = left, right
        if root_left is None:
            root_left = left
        else:
            attach(root_left, left)
        if root_right is None:
            root_right = right
        else:
            attach(root_right, right)
    return root_left, root_right


def nodes_per_level(root):
    q = deque([(root, 0)])
    result = {}
    while q:
        node, depth = q.popleft()
        if node is not None:
            if depth not in result:
                result[depth] = []
            result[depth].append(node)
            q.append((node.left, depth + 1))
            q.append((node.right, depth + 1))
    return list(result.values())


def msg_per_level(root):
    return ["".join([x.symbol for x in xs]) for xs in nodes_per_level(root)]


def msg(root):
    return max(msg_per_level(root), key=len)


for part in "123":
    rl, rr = parsed(data[part])
    result = msg(rl) + msg(rr)
    print(f"Part {part}:", result)
