SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = f.readlines()

values = {}

for v in map(int, data):
    if v in values:
        values[v] += 1
    else:
        values[v] = 1

values = [(k, v) for k, v in values.items()]
values.sort(key=lambda x: x[1], reverse=True)
p1 = values[0][0] * values[1][0] * values[2][0]
p2 = values[-1][0] * values[-2][0] * values[-3][0]
print(f'{p1} {p2}')