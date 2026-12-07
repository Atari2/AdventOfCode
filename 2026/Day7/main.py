import re
from typing import NamedTuple
import numpy

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


patt = re.compile(r'(\w+) is (?:(?:at )?([+-]?\d+),([+-]?\d+)(?: from (\w+))?|between (\w+) and (\w+))')
with open(filename, 'r') as f:
    data = f.readlines()

class XYCoord(NamedTuple):
    x: int
    y: int

class DistanceCoord(NamedTuple):
    target: str
    dist: XYCoord

class BetweenCoord(NamedTuple):
    left: str
    right: str

class Coord:
    name: str
    value: XYCoord | None
    dist: DistanceCoord | None
    between: BetweenCoord | None

    def __init__(self, s: str, f: str | int, t: str | int, e: str, r: str, l: str):
        self.name = s
        self.between = None
        self.value = None
        self.dist = None
        if r and l:
            self.between = BetweenCoord(r, l)
        elif e:
            self.dist = DistanceCoord(e, XYCoord(int(f), int(t)))
        else:
            self.value = XYCoord(int(f), int(t))

coord_list: list[Coord] = []
for line in data:
    if match := patt.fullmatch(line.strip()):
        coord_list.append(Coord(*match.groups()))
names = set()
for v in coord_list:
    names.add(v.name)
    if v.dist:
        names.add(v.dist.target)
    elif v.between:
        names.add(v.between.left)
        names.add(v.between.right)

name_column_mapping = {
    k: i for i, k in enumerate(names)
}
a = numpy.zeros((len(coord_list), len(names)))
b = numpy.zeros((len(coord_list), 2))
for i, c in enumerate(coord_list):
    if c.value:
        a[i][name_column_mapping[c.name]] = 1
        b[i][0] = c.value.x
        b[i][1] = c.value.y
    elif c.dist:
        a[i][name_column_mapping[c.name]] = 1
        a[i][name_column_mapping[c.dist.target]] = -1
        b[i][0] = c.dist.dist.x
        b[i][1] = c.dist.dist.y
    elif c.between:
        a[i][name_column_mapping[c.name]] = 2
        a[i][name_column_mapping[c.between.right]] = -1
        a[i][name_column_mapping[c.between.left]] = -1

v,_,_,_ = numpy.linalg.lstsq(a, b)
sx,sy = map(round, v[name_column_mapping['SHOVEL']])
xx,xy = map(round, v[name_column_mapping['X']])
print(f'{sx},{sy} {xx},{xy}')