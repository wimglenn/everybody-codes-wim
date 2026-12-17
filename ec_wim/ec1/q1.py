"""
Echoes of Enigmatus [ No. 1 ]
Quest 1: EniCode
https://everybody.codes/event/1/quests/1
"""
from ecd import data


def eni(n, x, m, part):
    limit = None if part == "1" else 5
    stack = []
    seen = {}
    p = 1
    i = 0
    T = None
    mod_sum = 0
    while i < x:
        i += 1
        p *= n
        p %= m
        mod_sum += p
        if T is None and p in seen and limit is not None:
            T = i - seen[p]  # mods are periodic with period T
            trim = (x - limit - i)//T - 1
            if x - limit - i + trim > 0:
                mod_sum += sum(stack[-T:]) * trim
                i += trim * T  # short-circuit
        seen[p] = i
        stack.append(p)
    full_result = stack[::-1][:limit]
    result = mod_sum if part == "3" else int("".join(map(str, full_result)))
    return result


for part in "123":
    result = 0
    for line in data[part].splitlines():
        a, b, c, x, y, z, m = [int(x.split("=")[1]) for x in line.split()]
        s = eni(a, x, m, part) + eni(b, y, m, part) + eni(c, z, m, part)
        if s > result:
            result = s
    print(f"Part {part}:", result)
