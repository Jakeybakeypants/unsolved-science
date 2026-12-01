from fractions import Fraction as F
from itertools import product

# Each model row describes one stratum: weight, P(A=1), and outcome risks under A=0 and A=1.
# A is a binary attitude measure and Y is a binary race-related outcome.
# These are synthetic models, not estimates from the source paper.
models = {
    'randomized attitude': [(F(1), F(1, 2), F(1, 4), F(3, 4))],
    'unmeasured confounding': [
        (F(1, 2), F(1, 10), F(7, 40), F(3, 40)),
        (F(1, 2), F(9, 10), F(37, 40), F(33, 40)),
    ],
}

def observed_cell(rows, a, y):
    total = F(0)
    for weight, propensity, risk0, risk1 in rows:
        risk = risk1 if a else risk0
        total += weight * (propensity if a else 1 - propensity) * (risk if y else 1 - risk)
    return total

cells = list(product(range(2), repeat=2))
joints = []
effects = []
for label, rows in models.items():
    assert sum(row[0] for row in rows) == 1
    assert all(0 < value < 1 for row in rows for value in row[1:])
    joint = {cell: observed_cell(rows, *cell) for cell in cells}
    assert sum(joint.values()) == 1
    risks = [joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in range(2)]
    accuracy = sum(max(joint[a, 0], joint[a, 1]) for a in range(2))
    effect = sum(weight * (risk1 - risk0) for weight, _, risk0, risk1 in rows)
    joints.append(joint)
    effects.append(effect)
    print(label)
    print('  P(A,Y) in order 00, 01, 10, 11:', ', '.join(str(joint[cell]) for cell in cells))
    print(f'  Observed risk difference: {float(risks[1] - risks[0]):+.2f}')
    print(f'  Optimal prediction accuracy from A: {float(accuracy):.2%}')
    print(f'  Intervention risk difference: {float(effect):+.2f}')

tv = sum(abs(joints[0][cell] - joints[1][cell]) for cell in cells) / 2
assert tv == 0
assert effects == [F(1, 2), F(-1, 10)]
print(f'Total variation between observable laws: {tv}')
print(f'Intervention effects have opposite signs and differ by {float(abs(effects[0] - effects[1])):.2f}.')
print('Independent replication of the same observational design cannot identify the causal sign.')
