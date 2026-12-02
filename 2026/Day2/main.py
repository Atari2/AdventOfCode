import collections

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()


pat = 'roygbv'
choices = {
    'r': 'vbgyor',
    'o': 'rvbgyo',
    'y': 'orvbgy',
    'g': 'yorvbg',
    'b': 'gyorvb',
    'v': 'bgyorv'
}

def calc_dist_p1(line: str, waypoint = 'r') -> int:
    dist = 0
    for c in line:
        dist += (6 - s + e) if (s := pat.index(waypoint)) >= (e := pat.index(c)) else (e - s)
        waypoint = c
    return dist

def calc_dist_p2(line: str) -> int:
    counts = dict(collections.Counter(line))
    dist = 0
    current = next(c for c in pat if c in line)
    while counts:
        w = next((y for y in choices[current] if y in counts), None)
        dist += (counts[current] - 1) * 6 + calc_dist_p1(w, waypoint=current)
        del counts[current]
        current = w
    return dist

for line in data:
    print(f'{calc_dist_p1(line)} {calc_dist_p2(line)}')