import ast
import sys
from functools import cache
from pathlib import Path

from readchar import readkey

import ecd


here = Path(__file__).parent


e = 2026
q = 15
p = 1
i = 24


if sys.argv[-2].isdigit() and sys.argv[-1].isdigit():
    e = int(sys.argv[-2])
    q = int(sys.argv[-1])


@cache
def get_bonus(quest, event):
    return ecd.get_bonus(quest=quest, event=event)


@cache
def get_doc(quest, event):
    script = here / f"ec{event}"
    if event < 2000:
        script /= f"q{quest}.py"
    else:
        script /= f"q{quest:02d}.py"
    return ast.get_docstring(ast.parse(script.read_text()))


while True:
    doc = get_doc(q, e)
    inputs, answers = get_bonus(q, e)
    data = inputs[str(p)][i]
    answer = answers[str(p)][i]

    print("\033c")
    print(doc)
    print(f"event={e} quest={q} part={p} seed={i+1}")
    print(f"Part {p}: {answer}")
    print()
    print()
    print(data)
    print()

    k = readkey()
    match k:
        case "x":
            print()
            break
        case "\x1b[A":
            i -= 10
        case "\x1b[B":
            i += 10
        case "\x1b[C":
            i += 1
        case "\x1b[D":
            i -= 1
        case "1":
            p = 1
        case "2":
            p = 2
        case "3":
            p = 3
        case "p":
            p += 1
            if p == 4:
                p = 1
        case "P":
            p -= 1
            if p == 0:
                p = 3
        case "q":
            q += 1
            if q == 21:
                q = 1
            if e < 2000 and q == 4:
                q = 1
        case "Q":
            q -= 1
            if q == 0:
                q = 3 if e < 2000 else 20
        case "e":
            e += 1
            if e == 5:
                e = 2024
            if e == 2027:
                e = 1
                q = 3
        case "E":
            e -= 1
            if e == 2023:
                e = 4
                if q > 3:
                    q = 3
            if e == 0:
                e = 2026
    i %= 100
