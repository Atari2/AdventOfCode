import itertools
import re

SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()

def find_repeating(line: str):
    rep = ''
    ll = len(line)
    for c in line:
        rep += c
        nr = (ll // len(rep)) + 1
        repeated = rep * nr
        if repeated.startswith(line):
            return len(rep)
    return len(rep)

def find_repeating_re(line: str):
    rep = []
    ll = len(line)
    dots = True
    for i, c in enumerate(line, 1):
        rep.append(f'[{c}?]' if c != '?' else r'.')
        if c != '?':
            dots = False
        if not dots:
            nr = (ll // i)
            aclen = nr * i
            rem = ll - aclen
            p = re.compile(rf'(?:{''.join(rep)}){{{nr}}}{''.join(rep[:rem])}')
            if p.fullmatch(line + ''):
                return i
    return i
    

def replace_with_letters(orig: str, repl: tuple[str, ...]) -> str:
    replaced = list(orig)
    for c in repl:
        index = replaced.index('?')
        replaced[index] = c
    return ''.join(replaced)

def instructions(orig: str) -> int:
    # special cases
    line = orig.rstrip('?')
    
    # 1 or 0 letters
    qq = line.count('?')
    if qq >= len(line) - 1:
        return 1
    # no question marks
    if qq == 0:
        return find_repeating(line)

    a = find_repeating_re(orig)

    uniq = set(line.replace('?', ''))
    minr = len(line)
    if qq > 6:
        raise RuntimeError('yikes')
    for comb in itertools.product(uniq, repeat=qq):
        rep = find_repeating(replace_with_letters(line, comb))
        minr = min(minr, rep)
        if minr == 1:
            # 1 is the absolute minimum
            break

    if a != minr:
        pass
    return minr


def instructions_sl(orig: str) -> int:
    return find_repeating_re(orig)

p1 = 0
nlines = len(data)
for i, line in enumerate(data):
    line = line.strip()
    c = instructions(line)
    p1 += c

singleline = ''.join([l.strip() for l in data])
p2 = instructions_sl(singleline)

print(f'{p1} {p2}')