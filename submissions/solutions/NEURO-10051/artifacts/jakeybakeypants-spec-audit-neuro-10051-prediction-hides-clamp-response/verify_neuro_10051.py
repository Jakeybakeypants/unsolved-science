from fractions import Fraction as F
from itertools import product

BITS = (0, 1)
FAIR = {0: F(1, 2), 1: F(1, 2)}
READOUT_NOISE = {0: F(41, 50), 1: F(9, 50)}
LOCAL_NOISE = {0: F(9, 10), 1: F(1, 10)}

def joint(model, clamp=None):
    law = dict.fromkeys(product(BITS, repeat=2), F(0))
    if model == 'reduced':
        for raw, noise in product(BITS, repeat=2):
            x = raw if clamp is None else clamp
            y = x ^ noise
            law[x, y] += FAIR[raw] * READOUT_NOISE[noise]
    else:
        for z, nx, ny in product(BITS, repeat=3):
            x = z ^ nx if clamp is None else clamp
            y = z ^ ny
            law[x, y] += FAIR[z] * LOCAL_NOISE[nx] * LOCAL_NOISE[ny]
    assert sum(law.values()) == 1
    return law

def brier(law, forecast):
    return sum(weight * (forecast[x] - y) ** 2 for (x, y), weight in law.items())

passive = joint('latent')
reduced = joint('reduced')
forecast = {x: reduced[x, 1] / (reduced[x, 0] + reduced[x, 1]) for x in BITS}
baseline = dict.fromkeys(BITS, F(1, 2))
gap = sum(abs(passive[k] - reduced[k]) for k in passive) / 2
score = brier(passive, forecast)
base = brier(passive, baseline)
assert gap == 0 and score == F(369, 2500) < base == F(1, 4)
print('Passive joint total variation:', gap)
print(f'Passive Brier: reduced={float(score):.4f}, illustrative baseline={float(base):.4f}')

responses = {m: [joint(m, x)[x, 1] for x in BITS] for m in ('latent', 'reduced')}
assert responses['latent'] == [F(1, 2), F(1, 2)]
assert responses['reduced'] == [F(9, 50), F(41, 50)]
for m, (p0, p1) in responses.items():
    print(f'{m}: P(Y=1 | do(X=0))={float(p0):.2f}, P(Y=1 | do(X=1))={float(p1):.2f}, contrast={float(p1-p0):.2f}')
excess = sum(brier(joint('latent', x), forecast) - brier(joint('latent', x), baseline) for x in BITS) / 2
assert excess == F(64, 625)
print(f'Excess Brier under balanced clamps in latent model: {float(excess):.4f}')
