from collections import defaultdict
from heapq import heapify, heappop

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
    fixed_coords = {
        1: (11, 20),
        2: (10, 22),
        3: (12, 20)
    }
    id_to_search = 7
else:
    fixed_coords = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35)
    }
    id_to_search = 2026
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()

lights: dict[int, list[int]] = defaultdict(list)

for line in data:
    l1, conns = line.split('-', 1)
    conns = list(map(int, conns.split(',')))
    l1 = int(l1)
    lights[l1].extend(conns)
    for l in conns:
        lights[l].append(l1)

class pqi:
    l: int
    p: int

    def __init__(self, l: int, p: int):
        self.l = l
        self.p = p

    def __lt__(self, other):
        return self.p < other.p

    def __gt__(self, other):
        return self.p > other.p

    def __repr__(self):
        return f'{self.l} -> {self.p}'

def djikstra(lights: dict[int, list[int]], source: int):
    dist = {source: 0}
    prev = {}
    q = [pqi(source, 0)]

    for v in lights:
        if v != source:
            prev[v] = None
            dist[v] = 999
            q.append(pqi(v, 999))

    heapify(q)

    while q:
        u = heappop(q)
        for v in lights[u.l]:
            alt = dist[u.l] + 1
            if alt < dist[v]:
                prev[v] = u.l
                dist[v] = alt
                for e in q:
                    if e.l == v:
                        e.p = alt
                        break
                heapify(q)

    return dist, prev

corners = [(k, v) for k, v in lights.items() if len(v) == 2]
ds: list[set[tuple[int, int]]] = []
for c, l in corners:
    dist, _ = djikstra(lights, c)
    ds.append({(l, d) for l, d in dist.items()})
d1, d2, d3, d4 = ds
centre = d1.intersection(d2).intersection(d3).intersection(d4).pop()[0]

def calc_pos(to_search: int):
    distances, _ = djikstra(lights, to_search)
    filtered_distances = {k: v for k, v in distances.items() if k in fixed_coords}
    deltas: dict[int, tuple[tuple[int, int], set[tuple[int, int]]]] = {}
    for sl, dl in filtered_distances.items():
        (sx, sy) = fixed_coords[sl]
        deltas[sl] = (fixed_coords[sl], set())
        for dx in range(dl+1):
            dy = dl - dx
            possible_positions = {(sx + dx, sy + dy), (sx - dx, sy + dy), (sx + dx, sy - dy), (sx - dx, sy - dy)}
            deltas[sl][1].update(possible_positions)

    ps: list[set[tuple[int, int]]] = []
    for _, (_, positions) in deltas.items():
        ps.append(positions)
    p2 = ps[0]
    for p in ps[1:]:
        p2.intersection_update(p)
    return p2

lights_not_fixed = set(lights.keys()).difference(fixed_coords.keys())
real_pos = None
while lights_not_fixed and not real_pos:
    orig_len = len(lights_not_fixed)
    for l in lights_not_fixed:
        pos = calc_pos(l)
        if len(pos) == 1:
            fixed_coords[l] = pos.pop()
            to_find_pos = calc_pos(id_to_search)
            if len(to_find_pos) == 1:
                real_pos = to_find_pos.pop()
                break
    lights_not_fixed.difference_update(fixed_coords.keys())
    if len(lights_not_fixed) == orig_len:
        break

if real_pos:
    print(f"{centre} {','.join(map(str, real_pos))}")