from fractions import Fraction as F
from itertools import product
from math import log

# Two binary indicators, conditionally independent given a latent category.
CELLS = tuple(product((0, 1), repeat=2))


def joint(prevalence, false_positive, sensitivity):
    assert 0 < false_positive < sensitivity < 1
    return tuple(
        (1 - prevalence) * false_positive**sum(cell) * (1 - false_positive)**(2 - sum(cell))
        + prevalence * sensitivity**sum(cell) * (1 - sensitivity)**(2 - sum(cell))
        for cell in CELLS
    )


# Each period specifies prevalence, false-positive probability, sensitivity.
fixed = ((F(1, 4), F(3, 10), F(7, 10)), (F(3, 4), F(3, 10), F(7, 10)))
drift = ((F(3, 4), F(1, 10), F(5, 10)), (F(1, 4), F(5, 10), F(9, 10)))
changes = tuple(model[1][0] - model[0][0] for model in (fixed, drift))
assert changes == (F(1, 2), F(-1, 2))
print('Cell order:', CELLS)
for period, counts in enumerate(((39, 21, 21, 19), (19, 21, 21, 39))):
    a, b = (joint(*model[period]) for model in (fixed, drift))
    tv = sum(abs(x - y) for x, y in zip(a, b)) / 2
    assert tv == 0
    assert a == tuple(F(n, 100) for n in counts)
    scores = tuple(sum(n * log(float(p)) for n, p in zip(counts, law)) for law in (a, b))
    assert scores[0] == scores[1]
    print(f'Period {period}: counts={counts}; total variation={tv}; log-likelihood gap={scores[0] - scores[1]:.6f}; each indicator positive={float(a[2] + a[3]):.2f}')
print(f'Same observable laws at any sample size; latent changes: {100 * float(changes[0]):+.0f} versus {100 * float(changes[1]):+.0f} percentage points.')
