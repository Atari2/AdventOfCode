from collections import defaultdict, deque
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

def bfs(lights: dict[int, list[int]], source: int) -> set[tuple[int, int]]:
    dist = {source: 0}
    q = deque([source])
    while q:
        u = q.popleft()
        for v in lights[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return set(dist.items())

c1, c2, c3, _ = [k for k, v in lights.items() if len(v) == 2]
centre, _ = bfs(lights, c1).intersection(bfs(lights, c2)).intersection(bfs(lights, c3)).pop()

def calc_pos(to_search: int):
    distances = bfs(lights, to_search)
    filtered_distances = {k: v for k, v in distances if k in fixed_coords}
    deltas = set()
    for sl, dl in filtered_distances.items():
        (sx, sy) = fixed_coords[sl]
        sldelta = set()
        for dx in range(dl+1):
            dy = dl - dx
            possible_positions = {(sx + dx, sy + dy), (sx - dx, sy + dy), (sx + dx, sy - dy), (sx - dx, sy - dy)}
            sldelta.update(possible_positions)
        if deltas:
            deltas.intersection_update(sldelta)
        else:
            deltas.update(sldelta)
    return deltas

lights_not_fixed = set(lights.keys()).difference(fixed_coords.keys())
real_pos = None
while not real_pos:
    for l in lights_not_fixed:
        pos = calc_pos(l)
        if len(pos) == 1:
            fixed_coords[l] = pos.pop()
            to_find_pos = calc_pos(id_to_search)
            if len(to_find_pos) == 1:
                real_pos = to_find_pos.pop()
                break
    lights_not_fixed.difference_update(fixed_coords.keys())

print(f"{centre} {','.join(map(str, real_pos))}")