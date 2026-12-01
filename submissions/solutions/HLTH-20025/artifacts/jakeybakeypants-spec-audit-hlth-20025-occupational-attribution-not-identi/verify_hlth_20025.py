from fractions import Fraction as F

# Each row contains population mass, exposure probability,
# and incident disease outcomes under no exposure and exposure.
causal = [
    (F(1, 5), F(1, 2), 1, 1),
    (F(2, 5), F(1, 2), 0, 1),
    (F(2, 5), F(1, 2), 0, 0),
]

# An unobserved risk stratum influences both job exposure and disease.
# Within each stratum, exposure has no effect on disease onset.
confounded = []
for exposure, risk in [(F(1, 10), F(3, 20)), (F(9, 10), F(13, 20))]:
    confounded.extend([
        (risk / 2, exposure, 1, 1),
        ((1 - risk) / 2, exposure, 0, 0),
    ])


def measure(rows):
    joint = {(e, y): F(0) for e in (0, 1) for y in (0, 1)}
    risk0 = F(0)
    risk1 = F(0)
    caused_cases = F(0)
    for mass, exposure, y0, y1 in rows:
        joint[0, y0] += mass * (1 - exposure)
        joint[1, y1] += mass * exposure
        risk0 += mass * y0
        risk1 += mass * y1
        caused_cases += mass * exposure * (y0 == 0 and y1 == 1)
    assert sum(joint.values()) == 1
    scores = {e: joint[e, 1] / (joint[e, 0] + joint[e, 1]) for e in (0, 1)}
    brier = sum(p * (scores[e] - y) ** 2 for (e, y), p in joint.items())
    return joint, scores, brier, risk1 - risk0, caused_cases / joint[1, 1]


first = measure(causal)
second = measure(confounded)
assert first[:3] == second[:3]
assert first[2:] == (F(1, 5), F(2, 5), F(2, 3))
assert second[2:] == (F(1, 5), F(0), F(0))
print('Shared joint probabilities for (exposure, objectively diagnosed onset):')
for key, value in first[0].items():
    print(f'  {key}: {value}')
print(f'Shared calibrated onset scores: unexposed={first[1][0]}, exposed={first[1][1]}')
print(f'Shared population Brier score: {first[2]}')
for label, result in [('Causal', first), ('Confounded', second)]:
    print(f'{label} world: causal risk difference={result[3]}, caused fraction among exposed cases={result[4]}')