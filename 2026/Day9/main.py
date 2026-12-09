from enum import IntFlag
import numpy
import functools
import sys

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"

dir_n = 0b0000
dir_l = 0b0001
dir_r = 0b0010
dir_u = 0b0100
dir_d = 0b1000
dir_a = 0b1111

connections_map = {
    '|': dir_u | dir_d,
    '-': dir_l | dir_r,
    'F': dir_r | dir_d,
    '7': dir_l | dir_d,
    'L': dir_r | dir_u,
    'J': dir_l | dir_u,
    '.': dir_a,
    '#': dir_n
}
rdir_map = {
    dir_l: dir_r,
    dir_r: dir_l,
    dir_u: dir_d,
    dir_d: dir_u
}
time_map = {
    dir_u | dir_d: 2,
    dir_l | dir_r: 3,
    dir_r | dir_d: 5,
    dir_l | dir_d: 7,
    dir_r | dir_u: 11,
    dir_l | dir_u: 13,
}

def calc_micros(c, i, j):
    position_factor = 1+i+1000*j
    return time_map[c] * position_factor


def possible_offsets(i, j, nr, nc, dirs):
    offsets = []
    if i > 0 and (dirs & dir_u) != 0:
        offsets.append(((-1, 0), dir_u))
    if i < nr-1 and (dirs & dir_d) != 0:
        offsets.append(((+1, 0), dir_d))
    if j > 0 and (dirs & dir_l) != 0:
        offsets.append(((0, -1), dir_l))
    if j < nc-1 and (dirs & dir_r) != 0:
        offsets.append(((0, +1), dir_r))

    return offsets

with open(filename, 'r') as f:
    data = numpy.array([[connections_map[c] for c in line.strip()] for line in f.readlines()])


nrows, ncols = data.shape
changed = True
while changed:
    changed = False
    for i, r in enumerate(data):
        for j, c in enumerate(r):
            if c == dir_a:
                offs = [((ox, oy), d) for (ox, oy),d in possible_offsets(i, j, nrows, ncols, c) if (data[i+ox, j+oy] & rdir_map[d]) != 0]
                if len(offs) == 2:
                    changed = True
                    data[i][j] = functools.reduce(lambda acc, x: acc | x, map(lambda v: v[1], offs), initial=dir_n)
                elif len(offs) > 2:
                    valid = dir_n
                    for (ox, oy), d in offs:
                        if (data[i+ox, j+oy] & rdir_map[d]) != 0 and data[i+ox, j+oy] != dir_a:
                            valid |= d
                    if valid.bit_count() == 2:
                        changed = True
                        data[i][j] = valid

tot = 0
for i in range(nrows):
    for j in range(ncols):
        if (c := data[i, j]) in time_map:
            tot += calc_micros(c, i, j)

dir_tup = (dir_u, dir_d, dir_l, dir_r)
def is_loop(start: tuple[tuple[int, int], int], data):
    current = None
    prev = None
    pathlen = 0
    while start != current:
        if current == None:
            current = start
        pathlen += 1
        (i, j) = current
        (pi, pj) = prev if prev else (-1, -1)
        found = False
        v = data[i, j]
        for dir in dir_tup:
            if (v & dir) == 0:
                continue
            if found:
                break
            match dir:
                case 0b0001:
                    if ((i, j-1) != (pi, pj) or not prev) and ((data[i, j-1] & dir_r) != 0 and data[i, j-1] != dir_a):
                        prev = current
                        current = (i, j-1)
                        found = True
                case 0b0010:
                    if ((i, j+1) != (pi, pj) or not prev) and ((data[i, j+1] & dir_l) != 0 and data[i, j+1] != dir_a):
                        prev = current
                        current = (i, j+1)
                        found = True
                case 0b0100:
                    if ((i-1, j) != (pi, pj) or not prev) and ((data[i-1, j] & dir_d) != 0 and data[i-1, j] != dir_a):
                        prev = current
                        current = (i-1, j)
                        found = True
                case 0b1000:
                    if ((i+1, j) != (pi, pj) or not prev) and ((data[i+1, j] & dir_u) != 0 and data[i+1, j] != dir_a):
                        prev = current
                        current = (i+1, j)
                        found = True
        if not found:
            return False, None
    return True, pathlen

ps = numpy.argwhere(data == dir_a)
n_traces = numpy.sum(data != dir_n)
start = ps[0]

def explore(data, dots, k=0):
    if k == len(dots):
        ok, pathlen = is_loop(tuple(dots[0]), data)
        return ok and pathlen == n_traces
    i, j = dots[k]
    for c in time_map:
        offs = possible_offsets(i, j, nrows, ncols, c)
        if len(offs) < 2:
            continue
        valid = True
        for (ox, oy), d in possible_offsets(i, j, nrows, ncols, dir_a):
            n = data[i+ox, j+oy]
            if n != dir_a and ((c & d) != 0) != ((n & rdir_map[d]) != 0):
                valid = False
        if not valid:
            continue
        data[i, j] = c
        ok, pathlen = False, None
        if all(data[i+ox, j+oy] != dir_a for (ox, oy), _ in offs):
            ok, pathlen = is_loop((i, j), data)
        if (not ok or pathlen == n_traces) and explore(data, dots, k+1):
            return True
    data[i, j] = dir_a
    return False

sys.setrecursionlimit(4000)
explore(data, ps)
tot2 = 0
for i in range(nrows):
    for j in range(ncols):
        if (c := data[i, j]) in time_map:
            tot2 += calc_micros(c, i, j)
            
print(f'{tot} {tot2}')
