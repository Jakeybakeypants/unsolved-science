from fractions import Fraction as F
from itertools import product

BITS = (0, 1)
# U: nest context; B: brightness; D: predation; Y: reproductive success.
p_bright = (F(1, 4), F(3, 4))
p_predation = (F(1, 5), F(3, 10))
# Rows index B and columns index U. Entries are P(Y=1 | D=0, B, U).
models = {
    'A': ((F(1, 2), F(1, 2)), (F(3, 5), F(3, 5))),
    'B': ((F(2, 5), F(4, 5)), (F(3, 10), F(7, 10))),
}


def joint(q, b, d, y):
    total = F(0)
    for u in BITS:
        pb = p_bright[u] if b else 1 - p_bright[u]
        pd = p_predation[b] if d else 1 - p_predation[b]
        py = F(0) if d else q[b][u]
        total += F(1, 2) * pb * pd * (py if y else 1 - py)
    return total


def do_success(q, b):
    return (1 - p_predation[b]) * sum(q[b]) / 2


cells = list(product(BITS, repeat=3))
a, b = models['A'], models['B']
ja = [joint(a, *cell) for cell in cells]
jb = [joint(b, *cell) for cell in cells]
gap = max(abs(x - y) for x, y in zip(ja, jb))
assert sum(ja) == sum(jb) == 1 and gap == 0
print(f'Maximum difference across all eight observed joint probabilities: {gap}')
print(f'Causal predation penalty in both models: {100 * float(p_predation[1] - p_predation[0]):+.1f} percentage points')
for level in BITS:
    success = sum(joint(a, level, d, 1) for d in BITS)
    marginal = sum(joint(a, level, d, y) for d, y in product(BITS, repeat=2))
    print(f'Observed reproductive success at brightness {level}: {float(success / marginal):.1%}')
for name, q in models.items():
    dull, bright = (do_success(q, level) for level in BITS)
    print(f'Model {name}: intervention success dull={float(dull):.1%}, bright={float(bright):.1%}; effect={100 * float(bright - dull):+.1f} percentage points')
assert do_success(a, 1) - do_success(a, 0) == F(1, 50)
assert do_success(b, 1) - do_success(b, 0) == -F(13, 100)
