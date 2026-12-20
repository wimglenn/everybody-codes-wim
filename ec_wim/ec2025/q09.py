"""
The Song of Ducks and Dragons [ 2025 ]
Quest 9: Encoded in the Scales
https://everybody.codes/event/2025/quests/9
"""
from ecd import data


def masks(seq):
    result = dict.fromkeys("ATCG", 0)
    for i, char in enumerate(seq):
        result[char] |= 1 << i
    return result


def find_parents(i0, m, L):
    results = set()
    cm = m[i0]
    candidates = []
    half = L // 2  # at least one parent has to match half the sequence
    for i in range(len(m)):
        if i == i0:
            continue
        ms = m[i]
        x = 0
        for char, mask in cm.items():
            x |= ms[char] & mask
        if x.bit_count() >= half:
            candidates.append(i)
    for i in candidates:
        if i == i0:
            continue
        m0 = m[i]
        for j in range(len(m)):
            m1 = m[j]
            if j == i0 or j == i:
                continue
            for c in "ATCG":
                child = cm[c]
                parent0 = m0[c]
                parent1 = m1[c]
                parent_mask = child & (parent0 | parent1)
                if parent_mask != child:
                    break
            else:
                results.add(frozenset([i, j]))
    return results


def similarity_degree(child, parent0, parent1):
    x0 = sum(x == y for x, y in zip(child, parent0))
    x1 = sum(x == y for x, y in zip(child, parent1))
    return x0 * x1


for part, raw in data.items():
    sequences = [x.split(":")[-1] for x in raw.splitlines()]
    L = len(sequences[0])
    m = [masks(x) for x in sequences]
    graph = {}
    result = 0
    for i in range(len(sequences)):
        parents = find_parents(i, m, L)
        if len(parents) == 1:
            [(i0, i1)] = parents
            graph[i] = i0, i1
            result += similarity_degree(sequences[i], sequences[i0], sequences[i1])
    if part in "12":
        print(f"Part {part}: {result}")
    else:
        components = [frozenset([i]) for i in range(len(sequences))]
        for i, (i0, i1) in graph.items():
            merge = components[i] | components[i0] | components[i1]
            for i in merge:
                components[i] = merge
        biggest_family = max(components, key=len)
        result = sum(biggest_family) + len(biggest_family)
        print("Part 3:", result)
