SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()

seed = data[0].split(' ')[-1].strip()
start_index = int(data[1].split(' ')[-1])
psw_len = int(data[2].split(' ')[-1])
start_index_p2 = start_index + 100000000000000
step = 1
length = len(seed)
while length < (start_index + psw_len):
    new_part = seed[step-1:step*2-1][::-1]
    seed = seed + new_part
    length += len(new_part)
    step += 1

p1 = seed[start_index-1:start_index+psw_len-1]
print(f'{p1}')