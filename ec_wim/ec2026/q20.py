data = {}
data["1"] = """\
5 - 4 = 9 - 8
2 + 1 = 3 + 0
6 + 7 = 4 + 9
1 + 2 = 3 + 4"""
data["2"] = """\
10 + 2A = 13 + 27
98 - 54 = 76 - 32
10 + 12 = 30 - 9
20 - 10 = 5 + 5"""
data["3"] = """\
1 + 1 = 5 - 1
1 + 1 = 3 - 3
0 - 1 = 1 + 7
1 + 1 = 1 - 6
1 + 1 = 2 - 1
1 + 1 = 5 + 7
1 + 4 = 9 - 9
1 + 1 = 2 + 9
1 + 1 = 1 + 2"""  # 125
data["3"] = """\
4469 - 5934 = 1631 - 2AA7
8471 - 2276 = 4510 + 2736
A767 - 6104 = 1825 + 2538
9961 + 1140 = 5963 + 2974
9188 - 406A = 3598 + 1533
96A6 - 1606 = 4676 - 3524
9114 - 15A2 = 5258 + 2371
7023 - 2209 = 1433 + 3436
921A - 2696 = 2A91 + 3688
8492 - 2055 = 4186 + 3260
1234 + 4567 = 8901 + 2345"""  # 693


from ecd import data


def tobase(n, b=11):
    if n == 0:
        return "0"
    digits = []
    while n:
        n, r = divmod(n, b)
        digits.append(r)
    return digits[::-1]


segments = dict(zip("0123456789+-= A", [6, 2, 5, 5, 4, 5, 6, 3, 7, 6, 2, 1, 2, 0, 6]))


result = 0
for line in data["1"].splitlines():
    s = sum(segments[x] for x in line)
    if eval(line.replace("=", "==")):
        result += s
print("Part 1:", result)


n = 0
for line in data["2"].splitlines():
    s = sum(segments[x] for x in line)
    parts = line.split()
    for i in range(0, len(parts), 2):
        parts[i] = str(int(parts[i], base=11))
    line = " ".join(parts)
    if eval(line.replace("=", "==")):
        n += s
digits = tobase(n)
result = "".join([str(x) if x < 10 else "A" for x in digits])
print("Part 2:", result)


