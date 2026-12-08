SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()

def getlen(sl: int, step: int):
    return sl + (step * (step-1)) // 2

def solve_p1(seed, length, start_index, psw_len):
    step = 1
    while length < (start_index + psw_len):
        new_part = seed[step-1:step*2-1][::-1]
        seed = seed + new_part
        length += len(new_part)
        step += 1

    p1 = seed[start_index-1:start_index+psw_len-1]
    return p1

def find_step(sl: int, pos: int) -> int:
    lo, hi = 1, pos
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if getlen(sl, mid) < pos:
            lo = mid
        else:
            hi = mid - 1
    return lo


def letter_at(seed: str, pos: int) -> str:
    sl = len(seed)
    while pos > sl:
        n = find_step(sl, pos)
        k = pos - getlen(sl, n) 
        pos = 2 * n - k
    return seed[pos - 1]

seed = data[0].split(' ')[-1].strip()
start_index = int(data[1].split(' ')[-1])
psw_len = int(data[2].split(' ')[-1])
start_index_p2 = start_index + 100000000000000
length = len(seed)

p1 = solve_p1(seed, length, start_index, psw_len)
p2 = ''.join(letter_at(seed, start_index_p2 + i) for i in range(psw_len))

print(f'{p1} {p2}')