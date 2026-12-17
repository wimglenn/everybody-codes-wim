"""
Lord of the Wings [ 2026 ]
Quest 19: The Glasscraft
https://everybody.codes/event/2026/quests/19
"""
import itertools as it
from collections import Counter
from ecd import data


def part1(data, tr=None):
    s = data.replace("\n", "")
    if tr is not None:
        s = s.translate(tr)
    n2 = len(s) // 2
    cs = []
    for i in range(n2):
        val = frozenset([s[i], s[i + n2]])
        if "K" in val:
            val = frozenset(["K"])
        cs.append(val)
    c = Counter(cs)
    result = 1
    for col, count in c.most_common(3):
        result *= count
    return result


print("Part 1:", part1(data["1"]))


result = 0
for perm in it.permutations("CMYK"):
    tr = str.maketrans(dict(zip("1234", perm)))
    result = max(result, part1(data["2"], tr=tr))
print("Part 2:", result)


c = Counter(data["3"].replace("\n", ""))
N = sum(c.values()) - min(c.values())
q, r = divmod(N, 3)
if r == 0:
    result = q * q * q
elif r == 1:
    result = q * q * (q + 1)
else:
    result = q * (q + 1) * (q + 1)
print("Part 3:", result)
