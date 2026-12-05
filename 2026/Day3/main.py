from collections import defaultdict

import numpy
import math
import itertools

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"



with open(filename, 'r') as f:
    data = numpy.array([[1 if c == '#' else 0 for c in l.strip()] for l in f.readlines()])

def print_matrix(matrix):
    print('\n'.join(''.join('#' if c else '.' for c in row) for row in matrix))


def find_with_delta(matrix, i, j):
    delta = 1
    squares = 0
    while True:
        try:
            h = matrix[i + delta][j]
            v = matrix[i][j + delta]
            d = matrix[i + delta][j + delta]
            if h and v and d:
                squares += 1
        except IndexError:
            break 
        delta += 1
    return squares

def p1(data):
    squares = 0
    for i, row in enumerate(data):
        for j, cell in enumerate(row):
            if cell:
                squares += find_with_delta(data, i, j)
    return squares



const = math.sqrt(2)

# pattern to look for 
# [dist, dist, dist*sqrt(2)]

def check_patt(a, b, c, d1, d2, d3) -> int:
    if numpy.isclose(d1, d2) and numpy.isclose(d3,d1*const):
        dist_ab = numpy.linalg.norm(a - c)
        dist_bc = numpy.linalg.norm(b - c)
        return numpy.isclose(dist_ab, d1) and numpy.isclose(dist_bc, d2)
    return 0

# compute squared distance to avoid floating point inaccuracies and operations
def ds(p1: tuple[int, int], p2: tuple[int, int]) -> int:
    return (p1[0] - p2[0])**2 + (p1[1] - p2[1])**2

def find_squares(matrix):
    sq = 0
    positions = set(tuple(p) for p in numpy.argwhere(matrix == 1))
    for p in positions:
        by_dist = defaultdict(list)
        for o in positions:
            if o != p:
                by_dist[ds(o, p)].append(o)
        for d2, same in by_dist.items():
            for a, b in itertools.combinations(same, 2):
                if ds(a, b) == 2 * d2:
                    if (a[0] + b[0] - p[0], a[1] + b[1] - p[1]) in positions:
                        sq += 1
    return sq // 4     

print(p1(data))
print(find_squares(data))