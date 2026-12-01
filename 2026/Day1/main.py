SAMPLE_DATA: bool = False
if SAMPLE_DATA:
    filename = "sample_data.txt"
else:
    filename = "data.txt"


with open(filename, 'r') as f:
    data = map(int, f.readlines())

values = {}
for v in data:
    values.setdefault(v, 0)
    values[v] += 1

a, b, c, *_, d, e, f = map(lambda x: x[0], sorted(((k, v) for k, v in values.items()), key=lambda x: x[1], reverse=True))
p1 = a * b * c
p2 = d * e * f
print(f'{p1} {p2}')