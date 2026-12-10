from collections import deque
import heapq
import numpy

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"

cmap = {
    '#': 0,
    '@': 1,
    '.': 2,
    'S': 3
}

maps = []
with open(filename, 'r') as f:
    curr = []
    for line in f.readlines():
        if (s := line.strip()):
            curr.append([cmap[c] for c in s])
        else:
            maps.append(numpy.array(curr))
            curr = []

maps.append(numpy.array(curr))

OFFSETS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
def get_valid_offset(i, j, nrows, ncols, lab):
    offsets = []
    if i > 0 and lab[t := (i-1, j)]:
        offsets.append(t)
    if i < nrows - 1 and lab[t := (i+1, j)]:
        offsets.append(t)
    if j > 0 and lab[t := (i, j-1)]:
        offsets.append(t)
    if j < ncols - 1 and lab[t := (i, j+1)]:
        offsets.append(t)
    return offsets


def calc_distances(lab: numpy.ndarray) -> numpy.ndarray:
    nrows, ncols = lab.shape
    dist = numpy.full(lab.shape, -1, dtype=int)
    queue = deque()
    for s in numpy.argwhere(lab == cmap['S']):
        s = tuple(s)
        dist[s] = 0
        queue.append(s)
    while queue:
        i, j = queue.popleft()
        for n in get_valid_offset(i, j, nrows, ncols, lab):
            if dist[n] == -1:
                dist[n] = dist[i, j] + 1
                queue.append(n)
    return dist

def solve_map(lab: numpy.ndarray) -> tuple[int, list[str]]:
    dist = calc_distances(lab)
    return sum(int(dist[tuple(r)]) for r in numpy.argwhere(lab == cmap['@']))

def lower_bound(dist, state):
    return max(dist[i][j] for i, j in state)

def step(walkable, state, di, dj):
    new = []
    for i, j in state:
        ni, nj = i + di, j + dj
        new.append((ni, nj) if walkable[ni][nj] else (i, j))
    return tuple(new)

def solve_map_p2(lab: numpy.ndarray) -> int:
    walkable = (lab > 0).tolist()
    dist = calc_distances(lab).tolist()
    start = tuple((i,j) for i, j in numpy.argwhere(lab == cmap['@']))

    best = {start: 0}                   
    heap = [(lower_bound(dist, start), 0, start)]        
    while heap:
        _, cost, state = heapq.heappop(heap)
        if cost > best[state]:
            continue                     
        if lower_bound(dist, state) == 0:
            return cost                  
        for di, dj in OFFSETS:
            nxt = step(walkable, state, di, dj)
            if cost + 1 < best.get(nxt, float('inf')):
                best[nxt] = cost + 1
                heapq.heappush(heap, (cost + 1 + lower_bound(dist, nxt), cost + 1, nxt))


p1 = 1
p2 = 1
for lab in maps:
    p1 *= solve_map(lab)
    p2 *= solve_map_p2(lab)
print(p1, p2)