"""
Melody Made of Code [ No. 3 ]
Quest 2: How Quack Echoes Back
https://everybody.codes/event/3/quests/2
"""
import itertools as it
from collections import deque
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


def flood(z0, wall, max_flood=160):
    q = deque([z0])
    seen = set()
    while q:
        z0 = q.popleft()
        if z0 not in seen:
            seen.add(z0)
            if len(seen) > max_flood:
                return
            q += [z0 + dz for dz in dzs0 if z0 + dz not in wall]
    return seen


def flood_exterior(ext):
    q = deque([0])
    seen = set()
    while q:
        z = q.popleft()
        if z not in seen:
            seen.add(z)
            q += [z + dz for dz in dzs0 if z + dz in ext]
    return seen


z, bone, exterior = parsed(data["3"], pad=1)
f = flood_exterior(exterior)
interior = exterior - f
bone.update(interior)
bone_open = {zb + dz for dz in dzs0 for zb in bone if zb + dz not in bone}
dzs = it.cycle([z for z in dzs0 for _ in range(3)])
seen = {z, *bone}
i = 0
bone_open.discard(z)
while bone_open:
    for dz in dzs:
        if z + dz not in seen:
            z += dz
            seen.add(z)
            bone_open.discard(z)
            in_front = [z + dz, z + dz + dz*1j, z + dz - dz*1j]
            left = z - dz * 1j
            right = z + dz * 1j
            for zf in left, right, in_front[0]:
                if zf not in seen and any(zb in seen for zb in in_front):
                    fill = flood(zf, wall=seen)
                    if fill:
                        seen.update(fill)
                        bone_open.difference_update(fill)
            break
    i += 1
print("Part 3:", i)
