"""
Lord of the Wings [ 2026 ]
Quest 6: The Nullspiracy
https://everybody.codes/event/2026/quests/6
"""
from ecd import data


def parsed(data):
    graph = {}
    for line in data.splitlines():
        left, right = line.split(":")
        graph[left] = set(right.split(","))
    return graph


graph = parsed(data["1"])
stack = ["NULL"]
ingredients = set()
while stack:
    node = stack.pop()
    if node not in ingredients:
        ingredients.add(node)
        stack += graph.get(node, [])
result = len(ingredients) - 1
print("Part 1:", result)


graph = parsed(data["2"])
for key, vals in graph.items():
    if key == "NULL":
        continue
    while True:
        len_before = len(vals)
        tmp = set()
        for val in vals:
            tmp.update(graph.get(val, []))
        vals.update(tmp)
        if len(vals) == len_before:
            break
result = sum("NULL" in vals for vals in graph.values())
print("Part 2:", result)


graph = parsed(data["3"])
for key, vals in graph.items():
    if key.startswith("NULL"):
        continue
    while True:
        len_before = len(vals)
        tmp = set()
        for val in vals:
            tmp.update(graph.get(val, []))
        vals.update(tmp)
        if len(vals) == len_before:
            break
result = sum(sum(x.startswith("NULL") for x in vals) > 1 for vals in graph.values())
print("Part 3:", result)
