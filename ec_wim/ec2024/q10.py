"""
The Kingdom of Algorithmia [ 2024 ]
Quest 10: Shrine Needs to Shine
https://everybody.codes/event/2024/quests/10
"""
from collections import Counter
from ecd import data


def runic_word(A, x0=0, y0=0):
    xs = range(x0 + 2, x0 + 6)
    ys = range(y0 + 2, y0 + 6)
    done = False
    questions = {}
    while not done:
        done = True
        for y in ys:
            for x in xs:
                if A[y][x] == ".":
                    row = [A[y][x0 + x] for x in (0, 1, 6, 7)]
                    col = [A[y0 + y][x] for y in (0, 1, 6, 7)]
                    for c in row:
                        if c in col and c != "?":
                            A[y][x] = c
                            done = False
                            break
                    else:
                        interior_row = [A[y][x] for x in xs]
                        interior_col = [A[y][x] for y in ys]
                        counter = Counter(row + col)
                        counter -= Counter(interior_row + interior_col)
                        if counter["?"] == 1 and len(counter) == 2:
                            del counter["?"]
                            [(c, v)] = counter.items()
                            if v == 1:
                                A[y][x] = c
                                done = False
                                for b in 0, 1, 6, 7:
                                    if A[y][x0 + b] == "?":
                                        questions[y, x0 + b] = c
                                        A[y][x0 + b] = c
                                        break
                                    elif A[y0 + b][x] == "?":
                                        A[y0 + b][x] = c
                                        questions[y0 + b, x] = c
                                        break
    result = "".join(A[y][x] for y in ys for x in xs)
    if "." in result:
        result = ""
        for y, x in questions:
            A[y][x] = "?"
    return result


def power(word):
    return sum(i * (ord(x) - 64) for i, x in enumerate(word, 1))


A = [list(x) for x in data["1"].splitlines()]
result = runic_word(A)
print("Part 1:", result)

lines = data["2"].splitlines()
w = len(lines[0].split())
h = lines.count("") + 1
A = [list(x) for x in lines]
result = sum(power(runic_word(A, x0=9*x, y0=9*y)) for y in range(h) for x in range(w))
print("Part 2:", result)

lines = data["3"].splitlines()
w = lines[0].count("**") - 1
h = sum(not line.startswith("*") for line in lines) // 4
A = [list(x) for x in lines]
results = {}
while True:
    done = len(results)
    for y in range(h):
        for x in range(w):
            if (y, x) not in results:
                word = runic_word(A, x0=6*x, y0=6*y)
                if word:
                    results[y, x] = word
    if len(results) == done:
        break
result = sum(power(x) for x in results.values())
print("Part 3:", result)
