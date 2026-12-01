from fractions import Fraction

# Stratum order: neither diagnosis, B only, A only, both.
n = 100
positive = (34, 36, 36, 94)
negative = (6, 64, 64, 66)

def margins(c):
    return (c[0] + c[1], c[2] + c[3], c[0] + c[2], c[1] + c[3])

assert margins(positive) == margins(negative) == (70, 130, 70, 130)

def risks(c):
    return tuple(Fraction(k, n) for k in c)

def brier(c, pred):
    return sum(k * (1 - p) ** 2 + (n - k) * p ** 2
               for k, p in zip(c, pred)) / (4 * n)

# Additive prediction from the shared one-diagnosis margins.
m = tuple(Fraction(k, 2 * n) for k in margins(positive))
overall = Fraction(sum(positive), 4 * n)
baseline = tuple(m[a] + m[2 + b] - overall
                 for a in range(2) for b in range(2))
candidate = risks(positive)
print('Both populations: 100 per joint diagnosis stratum')
print('Shared event counts out of 200 by A=0, A=1, B=0, B=1:', margins(positive))
print('Same frozen additive baseline:', tuple(map(float, baseline)))
print('Same frozen candidate:', tuple(map(float, candidate)))
for name, c, expected in [('positive', positive, Fraction(49, 2500)),
                          ('negative', negative, Fraction(-147, 2500))]:
    p00, p01, p10, p11 = risks(c)
    assert p00 < min(p01, p10) and max(p01, p10) < p11
    interaction = p11 - p10 - p01 + p00
    base_loss = brier(c, baseline)
    candidate_loss = brier(c, candidate)
    improvement = base_loss - candidate_loss
    assert improvement == expected
    print(f'{name}: joint risk={float(p11):.2f}, interaction={float(interaction):+.2f}, '
          f'baseline Brier={float(base_loss):.4f}, candidate Brier={float(candidate_loss):.4f}, '
          f'improvement={float(improvement):+.4f}')
print('PROOF: identical diagnosis frequencies and single-diagnosis outcome margins do not preserve baseline ranking.')
