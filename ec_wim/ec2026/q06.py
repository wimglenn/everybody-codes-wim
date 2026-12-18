"""
Lord of the Wings [ 2026 ]
Quest 6: The Nullspiracy
https://everybody.codes/event/2026/quests/6
"""
from ecd import data


def parsed(data):
    graph = {}
    reverse = {}
    for line in data.splitlines():
        left, right = line.split(":")
        rights = right.split(",")
        graph[left] = set(rights)
        for right in rights:
            if right not in reverse:
                reverse[right] = set()
            reverse[right].add(left)
    return graph, reverse


def dfs(graph, initial):
    stack = [initial]
    seen = set()
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack += graph.get(node, [])
    return seen


graph, _ = parsed(data["1"])
ingredients = dfs(graph, "NULL")
print("Part 1:", len(ingredients) - 1)

_, graph = parsed(data["2"])
ingredients = dfs(graph, "NULL")
print("Part 2:", len(ingredients) - 1)

_, graph = parsed(data["3"])
i1 = dfs(graph, "NULLv1")
i2 = dfs(graph, "NULLv2")
i3 = dfs(graph, "NULLv3")
in2 = (i1 & i2) | (i1 & i3) | (i2 & i3)
print("Part 3:", len(in2))
