"""
Melody Made of Code [ No. 3 ]
Quest 2: How Quack Echoes Back
https://everybody.codes/event/3/quests/2
"""
import itertools as it
from ecd import data


def parsed(data, pad=0):
    z0 = None
    bone = set()
    exterior = set()
    lines = data.split()
    h = len(lines)
    w = len(lines[0])
    if pad:
        h += 2
        w += 2
        lines = [f".{x}." for x in lines]
        lines = ["."*w] + lines + ["."*w]
    for y, row in enumerate(lines):
        for x, val in enumerate(row):
            z = complex(x, y)
            if val == "@":
                z0 = z
                exterior.add(z)
            elif val == "#":
                bone.add(z)
            elif val == ".":
                exterior.add(z)
    return z0, bone, exterior


dzs0 = [-1j, 1, 1j, -1]
z, bone, _exterior = parsed(data["1"])
dzs = it.cycle(dzs0)
seen = {z}
while z not in bone:
    if all(z + dz in seen for dz in dzs0):
        raise Exception("stuck 1")
    for dz in dzs:
        if z + dz not in seen:
            z += dz
            seen.add(z)
            break
print("Part 1:", len(seen) - 1)


z, [bone], _exterior = parsed(data["2"])
bone_open = {bone + dz for dz in dzs0}
dzs = it.cycle(dzs0)
seen = {z, bone}
i = 0
while bone_open:
    if all(z + dz in seen for dz in dzs0):
        raise Exception("stuck 2")
    for dz in dzs:
        if z + dz not in seen:
            z += dz
            seen.add(z)
            bone_open.discard(z)
            if z + dz + dz*1j in seen and z + dz*1j not in seen:
                f = z + dz*1j
                if all(f + dz in seen for dz in dzs0):
                    seen.add(f)
                    bone_open.discard(f)
            if z + dz + dz * 1j in seen and z + dz -dz*1j in seen and z + dz not in seen:
                f = z + dz
                if all(f + dz in seen for dz in dzs0):
                    seen.add(f)
                    bone_open.discard(f)
            break
    i += 1
print("Part 2:", i)


def flood(z0, wall, aabb):
    x_min, x_max, y_min, y_max = aabb
    stack = [z0]
    seen = set()
    while stack:
        z0 = stack.pop()
        if z0 not in seen:
            seen.add(z0)
            if not (x_min <= z0.real <= x_max) or not (y_min <= z0.imag <= y_max):
                # flood fill escaped to infinity
                return
            stack += [z0 + dz for dz in dzs0 if z0 + dz not in wall]
    return seen


def flood_exterior(ext):
    stack = [0]
    seen = set()
    while stack:
        z = stack.pop()
        if z not in seen:
            seen.add(z)
            stack += [z + dz for dz in dzs0 if z + dz in ext]
    return seen


z, bone, exterior = parsed(data["3"], pad=1)
f = flood_exterior(exterior)
interior = exterior - f
bone.update(interior)
bone_open = {zb + dz for dz in dzs0 for zb in bone if zb + dz not in bone}
dzs = it.cycle([z for z in dzs0 for _ in range(3)])
seen = {z, *bone}

xs = [z.real for z in seen]
ys = [z.imag for z in seen]
x_min, x_max = min(xs), max(xs)
y_min, y_max = min(ys), max(ys)

i = 0
bone_open.discard(z)
while bone_open:
    if all(z + dz in seen for dz in dzs0):
        raise Exception("stuck 3")
    for dz in dzs:
        if z + dz not in seen:
            z += dz
            if z.real < x_min:
                x_min = z.real
            if z.real > x_max:
                x_max = z.real
            if z.imag < y_min:
                y_min = z.imag
            if z.imag > y_max:
                y_max = z.imag
            seen.add(z)
            bone_open.discard(z)
            in_front = [z + dz, z + dz + dz*1j, z + dz - dz*1j]
            left = z - dz * 1j
            right = z + dz * 1j
            for zf in left, right, in_front[0]:
                if zf not in seen and any(zb in seen for zb in in_front):
                    fill = flood(zf, wall=seen, aabb=(x_min, x_max, y_min, y_max))
                    if fill:
                        seen.update(fill)
                        bone_open.difference_update(fill)
            break
    i += 1
print("Part 3:", i)
