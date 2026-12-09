from enum import IntFlag
import numpy
import functools
import sys

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"

class DirF(IntFlag):
    NONE = 0b0000
    LEFT = 0b0001
    RIGHT = 0b0010
    UP = 0b0100
    DOWN = 0b1000
    ALL = 0b1111

connections_map = {
    '|': DirF.UP | DirF.DOWN,
    '-': DirF.LEFT | DirF.RIGHT,
    'F': DirF.RIGHT | DirF.DOWN,
    '7': DirF.LEFT | DirF.DOWN,
    'L': DirF.RIGHT | DirF.UP,
    'J': DirF.LEFT | DirF.UP,
    '.': DirF.ALL,
    '#': DirF.NONE
}
choices = connections_map.values()
rdir_map = {
    DirF.LEFT: DirF.RIGHT,
    DirF.RIGHT: DirF.LEFT,
    DirF.UP: DirF.DOWN,
    DirF.DOWN: DirF.UP
}
time_map = {
    DirF.UP | DirF.DOWN: 2,
    DirF.LEFT | DirF.RIGHT: 3,
    DirF.RIGHT | DirF.DOWN: 5,
    DirF.LEFT | DirF.DOWN: 7,
    DirF.RIGHT | DirF.UP: 11,
    DirF.LEFT | DirF.UP: 13,
}

def calc_micros(c, i, j):
    position_factor = 1+i+1000*j
    return time_map[c] * position_factor


def possible_offsets(i, j, nr, nc, dirs):
    offsets = []
    if i > 0 and (DirF.UP in dirs):
        offsets.append(((-1, 0), DirF.UP))
    if i < nr-1 and (DirF.DOWN in dirs):
        offsets.append(((+1, 0), DirF.DOWN))
    if j > 0 and (DirF.LEFT in dirs):
        offsets.append(((0, -1), DirF.LEFT))
    if j < nc-1 and (DirF.RIGHT in dirs):
        offsets.append(((0, +1), DirF.RIGHT))

    return offsets

with open(filename, 'r') as f:
    data = numpy.array([[connections_map[c] for c in line.strip()] for line in f.readlines()], dtype=DirF)


nrows, ncols = data.shape
changed = True
while changed:
    changed = False
    for i, r in enumerate(data):
        for j, c in enumerate(r):
            if c == DirF.ALL:
                offs = [((ox, oy), d) for (ox, oy),d in possible_offsets(i, j, nrows, ncols, c) if rdir_map[d] in data[i+ox, j+oy]]
                if len(offs) == 2:
                    changed = True
                    data[i][j] = functools.reduce(lambda acc, x: acc | x, map(lambda v: v[1], offs), initial=DirF.NONE)
                elif len(offs) > 2:
                    valid = DirF.NONE
                    for (ox, oy), d in offs:
                        if rdir_map[d] in data[i+ox, j+oy] and data[i+ox, j+oy] != DirF.ALL:
                            valid |= d
                    if len(valid) == 2:
                        changed = True
                        data[i][j] = valid

tot = 0
for i in range(nrows):
    for j in range(ncols):
        if (c := data[i, j]) in time_map:
            tot += calc_micros(c, i, j)

def is_loop(start: tuple[tuple[int, int], DirF], data):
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
        for dir in data[i, j]:
            if found:
                break
            match dir:
                case DirF.LEFT:
                    if ((i, j-1) != (pi, pj) or not prev) and (DirF.RIGHT in data[i, j-1] and data[i, j-1] != DirF.ALL):
                        prev = current
                        current = (i, j-1)
                        found = True
                case DirF.RIGHT:
                    if ((i, j+1) != (pi, pj) or not prev) and (DirF.LEFT in data[i, j+1] and data[i, j+1] != DirF.ALL):
                        prev = current
                        current = (i, j+1)
                        found = True
                case DirF.UP:
                    if ((i-1, j) != (pi, pj) or not prev) and (DirF.DOWN in data[i-1, j] and data[i-1, j] != DirF.ALL):
                        prev = current
                        current = (i-1, j)
                        found = True
                case DirF.DOWN:
                    if ((i+1, j) != (pi, pj) or not prev) and (DirF.UP in data[i+1, j] and data[i+1, j] != DirF.ALL):
                        prev = current
                        current = (i+1, j)
                        found = True
        if not found:
            return False, None
    return True, pathlen

ps = numpy.argwhere(data == DirF.ALL)
n_traces = numpy.sum(data != DirF.NONE)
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
        for (ox, oy), d in possible_offsets(i, j, nrows, ncols, DirF.ALL):
            n = data[i+ox, j+oy]
            if n != DirF.ALL and (d in c) != (rdir_map[d] in n):
                valid = False
        if not valid:
            continue
        data[i, j] = c
        ok, pathlen = False, None
        if all(data[i+ox, j+oy] != DirF.ALL for (ox, oy), _ in offs):
            ok, pathlen = is_loop((i, j), data)
        if (not ok or pathlen == n_traces) and explore(data, dots, k+1):
            return True
    data[i, j] = DirF.ALL
    return False

sys.setrecursionlimit(4000)
explore(data, ps)
tot2 = 0
for i in range(nrows):
    for j in range(ncols):
        if (c := data[i, j]) in time_map:
            tot2 += calc_micros(c, i, j)
            
print(f'{tot} {tot2}')
