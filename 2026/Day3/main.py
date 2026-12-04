import numpy
import math
import itertools

SAMPLE_DATA: bool = True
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


def find_squares(matrix):
    sq = 0
    positions = numpy.argwhere(matrix == 1)
    for p in positions:
        distances = [(o, numpy.linalg.norm(o - p)) for o in positions if not numpy.array_equal(o, p)]
        for comb in itertools.combinations(distances, 3):
            print(comb)
            (a, d1), (b, d2), (c, d3) = sorted(comb, key=lambda x: x[1])
            if check_patt(a, b, c, d1, d2, d3):
                sq += 1
    return sq // 4

        

print(p1(data))
print(find_squares(data))