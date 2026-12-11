from typing import Literal
import re

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()

patt = re.compile(r'acc = (?P<lhs>acc|-?\d+) (?P<op>[+-]) (?P<rhs>acc|-?\d+)(?: if acc (?P<cmp>[<>]) (?P<cmpop>-?\d+))?')

class Ins:
    lhs: int | Literal['acc']
    rhs: int | Literal['acc']
    op: Literal['+'] | Literal['-']
    cmp: Literal['<'] | Literal['>'] | None
    cmpop: int | None

    def __init__(self, groups: tuple[str, ...]):
        lhs, op, rhs, cmp, cmpop = groups
        self.lhs = int(lhs) if lhs != 'acc' else 'acc'
        self.op = op # type: ignore
        self.rhs = int(rhs) if rhs != 'acc' else 'acc'
        self.cmp = cmp # type: ignore
        self.cmpop = int(cmpop) if cmpop else None

    def _cmp(self, acc: int, new_acc: int):
        if self.cmp == '>':
            return new_acc if acc > self.cmpop else acc # type: ignore
        elif self.cmp == '<':
            return new_acc if acc < self.cmpop else acc # type: ignore
        return new_acc

    def exec(self, acc: int):
        rhs = self.rhs if self.rhs != 'acc' else acc
        lhs = self.lhs if self.lhs != 'acc' else acc
        new_acc = lhs + rhs if self.op == '+' else lhs - rhs
        return self._cmp(acc, new_acc)

    def rexec(self, out: tuple[int, int]) -> list[tuple[int, int]]:
        a, b = out

        if self.op == '+':
            y = self.rhs if self.rhs != 'acc' else self.lhs
            lo, hi = a - y, b - y
        else:
            lo, hi = (a + self.rhs, b + self.rhs) if self.rhs != 'acc' else (self.lhs - b, self.lhs - a)

        if self.cmp is None:
            return [(lo, hi)]

        if self.cmp == '<':
            ran = (lo, min(hi, self.cmpop - 1)) 
            skipped = (max(a, self.cmpop), b) 
        else:
            ran = (max(lo, self.cmpop + 1), hi) 
            skipped = (a, min(b, self.cmpop)) 

        return [r for r in (ran, skipped) if r[0] <= r[1]]

    def __repr__(self) -> str:
        return f'{self.lhs} {self.op} {self.rhs}' + (f' if acc {self.cmp} {self.cmpop}' if self.cmp else '')

def apply_all(insts: list[Ins], acc = 2026):
    for ins in insts:
        acc = ins.exec(acc)
    return acc

def merge(ranges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    for lo, hi in sorted(ranges):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged

insts: list[Ins] = []
for line in data:
    if match := patt.match(line):
        insts.append(Ins(match.groups()))
    else:
        print(f'Line {line} did not match')

p1 = apply_all(insts)

expected = 2026
routes: list[tuple[int, int]] = [(expected, expected)]
for n, ri in enumerate(insts[::-1], start=1):
    new_routes: list[tuple[int, int]] = []
    for r in routes:
        new_routes.extend(ri.rexec(r))
    routes = merge(new_routes)
p2 = sum(hi - lo + 1 for lo, hi in routes)
print(f'{p1} {p2}')

