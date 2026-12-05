import re
from abc import ABC, abstractmethod
from typing import Literal
import itertools

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"

pattern = re.compile(r"\[((?P<sign>[/*])?(?P<num>\d)|(?P<from>\d)->(?P<to>\d)|(?P<o>oct)|(?P<b>bksp))\]")


with open(filename, 'r') as f:
    data = f.read()


class Button(ABC):

    @abstractmethod
    def apply(self, value: int) -> int:
        ...

MAX_VALUE = 9999

class NumButton(Button):
    num: int
    sign: Literal['*'] | Literal['/'] | None

    def __init__(self, num: int, sign: str | None):
        super().__init__()
        self.num = num
        self.sign = sign
        

    def apply(self, value: int) -> int:
        if self.sign:
            v = value *  self.num if  self.sign == '*' else value //  self.num
        else:
            v = value * 10 +  self.num
        return value if v > MAX_VALUE else v

    def __repr__(self):
        return f'[{self.sign}{self.num}]' if self.sign else f'[{self.num}]'

class ReplButton(Button):
    f: str
    t: str

    def __init__(self, f: str, t: str):
        super().__init__()
        self.f = f
        self.t = t

    def apply(self, value: int) -> int:
        v = int(str(value).replace(self.f, self.t))
        return value if v > MAX_VALUE else v
    
    def __repr__(self):
        return f'[{self.f}->{self.t}]'

class OctalButton(Button):
    def apply(self, value: int) -> int:
        v = int(oct(value)[2:])
        return value if v > MAX_VALUE else v

    def __repr__(self):
        return '[oct]'

class BkspButton(Button):
    def apply(self, value: int) -> int:
        return value // 10
    
    def __repr__(self):
        return '[bksp]'

def apply_buttons(buttons: list[Button], value: int = 0) -> int:
    for b in buttons:
        value = b.apply(value)
    return value

buttons: list[Button] = []
for match in pattern.finditer(data):
    gd = match.groupdict()
    if num := gd.get('num'):
        buttons.append(NumButton(int(num), gd.get('sign')))
    elif (f := gd.get('from')) and (t := gd.get('to')):
        buttons.append(ReplButton(f, t))
    elif gd.get('o'):
        buttons.append(OctalButton())
    elif gd.get('b'):
        buttons.append(BkspButton())
    else:
        raise RuntimeError('Invalid')
numbers = set()
for comb in itertools.product(buttons, repeat=3):
    b1, b2, b3 = comb
    value = b3.apply(b2.apply(b1.apply(0)))
    numbers.add(value)

seen = set()

def explore_solution(value: int, pool: list[Button], seen: set[int]):
    stack = [value]
    while stack:
        value = stack.pop()
        for b in pool:
            new_value = b.apply(value)
            if new_value != value and new_value not in seen:
                seen.add(new_value)
                stack.append(new_value)


explore_solution(0, buttons, seen)

p1 = sum(numbers)
p2 = sum(seen)

print(f'{p1} {p2}')