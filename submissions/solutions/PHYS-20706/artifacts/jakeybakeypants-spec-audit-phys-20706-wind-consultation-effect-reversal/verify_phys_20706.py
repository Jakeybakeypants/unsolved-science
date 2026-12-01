from fractions import Fraction as F

# A is early consultation; Y is community support at follow-up.
# Each row gives population share, P(A=1), P(Y=1 under A=0),
# and P(Y=1 under A=1), conditional on a latent community type.
worlds = {
    'randomized consultation': [(100, 50, 30, 70)],
    'selective consultation': [(50, 10, 24, 7), (50, 90, 84, 77)],
}


def observable_joint(rows):
    joint = {(a, y): F(0) for a in range(2) for y in range(2)}
    for share, assignment, support0, support1 in rows:
        p_a = F(assignment, 100)
        for a, p in enumerate((1 - p_a, p_a)):
            q = F((support0, support1)[a], 100)
            joint[a, 0] += F(share, 100) * p * (1 - q)
            joint[a, 1] += F(share, 100) * p * q
    return joint


def policy_support(rows, a):
    return sum(F(row[0] * row[2 + a], 10000) for row in rows)


def brier(joint, predictions):
    return sum(p * (predictions[a] - y) ** 2 for (a, y), p in joint.items())


joints = [observable_joint(rows) for rows in worlds.values()]
assert joints[0] == joints[1]
print('Identical observable probabilities in both worlds:')
for (a, y), p in joints[0].items():
    print(f'  P(A={a}, Y={y}) = {float(p):.2f}')

# This is an illustrative baseline, not a catalog verifier.
constant = (F(1, 2), F(1, 2))
predictor = (F(3, 10), F(7, 10))
effects = []
for (name, rows), joint in zip(worlds.items(), joints):
    baseline, candidate = brier(joint, constant), brier(joint, predictor)
    assert (baseline, candidate) == (F(1, 4), F(21, 100))
    never, always = (policy_support(rows, a) for a in range(2))
    effects.append(always - never)
    print(f'{name}: Brier {float(baseline):.2f} -> {float(candidate):.2f}; '
          f'support if none consulted {float(never):.0%}, '
          f'if all consulted {float(always):.0%}; '
          f'causal effect {float(100 * (always - never)):+.0f} percentage points')

assert effects == [F(2, 5), -F(3, 25)]
print('Same full observable distribution and 16% lower Brier loss in both worlds,')
print('but recommending consultation everywhere lowers support by 12 points in the second world.')
