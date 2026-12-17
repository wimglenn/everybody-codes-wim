"""
Lord of the Wings [ 2026 ]
Quest 20: The Matchmatics
https://everybody.codes/event/2026/quests/20
"""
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


def transform(line):
    parts = line.split()
    for i in range(0, len(parts), 2):
        parts[i] = str(int(parts[i], base=11))
    return " ".join(parts).replace("=", "==")


n = 0
for line in data["2"].splitlines():
    s = sum(segments[x] for x in line)
    if eval(transform(line)):
        n += s
digits = tobase(n)
result = "".join([str(x) if x < 10 else "A" for x in digits])
print("Part 2:", result)


add_segment = {
    "0": "8",
    "1": "7",
    "3": "9",
    "5": "69",
    "6": "8",
    "9": "8",
    "-": "+",
    "A": "8",
}
remove_segment = {
    "6": "5",
    "7": "1",
    "8": "069A",
    "9": "35",
    "+": "-",
}
shift_segment = {
    "0": "69A",
    "2": "3",
    "3": "25",
    "5": "3",
    "6": "09A",
    "9": "06A",
    "A": "069",
}


def fix_with_shift(line):
    chars = list(line)
    for i, char in enumerate(chars):
        for translated_char in shift_segment.get(char, ""):
            chars[i] = translated_char
            translated_line = "".join(chars)
            if eval(transform(translated_line)):
                return translated_line
            chars[i] = char


def fix_with_move(line):
    chars = list(line)
    indices_remove = [i for i, c in enumerate(chars) if c in remove_segment]
    indices_add = [i for i, c in enumerate(chars) if c in add_segment]
    for i in indices_remove:
        for j in indices_add:
            if i != j:
                orig_char_i = chars[i]
                orig_char_j = chars[j]
                for translated_char_i in remove_segment[orig_char_i]:
                    for translated_char_j in add_segment[orig_char_j]:
                        chars[i] = translated_char_i
                        chars[j] = translated_char_j
                        translated_line = "".join(chars)
                        if eval(transform(translated_line)):
                            return translated_line
                        chars[i] = orig_char_i
                        chars[j] = orig_char_j


n = 0
for line in data["3"].splitlines():
    s = sum(segments[x] for x in line)
    if eval(transform(line)) or fix_with_shift(line) or fix_with_move(line):
        n += s
digits = tobase(n)
result = "".join([str(x) if x < 10 else "A" for x in digits])
print("Part 3:", result)
