from fractions import Fraction as F

# Each row is (stratum weight, probability of early angiography,
# favorable outcome probability under deferral, under early angiography).
randomized = [(F(1), F(1, 2), F(1, 2), F(7, 10))]
confounded = [
    (F(1, 2), F(3, 4), F(19, 20), F(17, 20)),
    (F(1, 2), F(1, 4), F(7, 20), F(1, 4)),
]


def observed(rows):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    for weight, propensity, p0, p1 in rows:
        for a, assigned, success in ((0, 1 - propensity, p0), (1, propensity, p1)):
            joint[a, 0] += weight * assigned * (1 - success)
            joint[a, 1] += weight * assigned * success
    return joint


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


joint = observed(randomized)
assert joint == observed(confounded)
assert sum(joint.values()) == 1
marginal = sum(mass for (a, y), mass in joint.items() if y == 1)
conditional = {a: joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)}
baseline = brier(joint, {0: marginal, 1: marginal})
challenger = brier(joint, conditional)
assert baseline == F(24, 100) and challenger == F(23, 100)
print('Exactly identical observed joint law in both worlds:')
for (a, y), mass in joint.items():
    print(f'  P(A={a}, Y={y}) = {float(mass):.3f}')
print(f'Observed favorable outcomes: deferred={float(conditional[0]):.2f}, early={float(conditional[1]):.2f}')
print(f'Illustrative Brier benchmark in both worlds: baseline={float(baseline):.2f}, challenger={float(challenger):.2f}, improvement={float(baseline - challenger):.2f}')
effects = []
for label, rows in (('Randomized assignment', randomized), ('Unmeasured prognostic selection', confounded)):
    deferred = sum(weight * p0 for weight, propensity, p0, p1 in rows)
    early = sum(weight * p1 for weight, propensity, p0, p1 in rows)
    effects.append(early - deferred)
    print(f'{label}: everyone deferred={float(deferred):.2f}, everyone early={float(early):.2f}, causal risk difference={float(early - deferred):+.2f}')
assert effects == [F(1, 5), F(-1, 10)]
print('The same baseline win is compatible with opposite causal conclusions.')
