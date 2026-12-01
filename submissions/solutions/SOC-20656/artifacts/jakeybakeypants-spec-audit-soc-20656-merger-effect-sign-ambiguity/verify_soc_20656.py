from fractions import Fraction as F
from itertools import product


# A is merger completion rather than blocking. Y is rival exit by a fixed horizon.
# U is an unobserved market type. Within each U, assignment and outcome noise are independent.
# Each row is (market share, completion probability, exit risk if blocked, exit risk if completed).
models = {
    'harm': [(F(1, 2), F(1, 8), F(1, 4), F(3, 4)),
             (F(1, 2), F(7, 8), F(1, 4), F(3, 4))],
    'benefit': [(F(1, 2), F(1, 8), F(7, 48), F(1, 48)),
                (F(1, 2), F(7, 8), F(47, 48), F(41, 48))],
}

cells = list(product((0, 1), repeat=2))
joints = {}
effects = {}
for name, rows in models.items():
    assert sum(w for w, p, r0, r1 in rows) == 1
    assert all(w > 0 and 0 < p < 1 and 0 <= r0 <= 1 and 0 <= r1 <= 1 for w, p, r0, r1 in rows)
    joint = dict.fromkeys(cells, F(0))
    for w, p, r0, r1 in rows:
        for a, y in cells:
            risk = (r0, r1)[a]
            joint[a, y] += w * (p if a else 1 - p) * (risk if y else 1 - risk)
    assert sum(joint.values()) == 1
    q = {a: joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)}
    brier = sum(joint[a, y] * (q[a] - y) ** 2 for a, y in cells)
    blocked = sum(w * r0 for w, p, r0, r1 in rows)
    completed = sum(w * r1 for w, p, r0, r1 in rows)
    joints[name] = joint
    effects[name] = completed - blocked
    assert q[1] - q[0] == F(1, 2) and brier == F(3, 16)
    print(f'{name}: observed exit risks {q[0]} and {q[1]}; observational Brier score {brier}')
    print(f'{name}: interventional exit risks {blocked} and {completed}; causal risk difference {effects[name]}')

tv = sum(abs(joints['harm'][c] - joints['benefit'][c]) for c in cells) / 2
assert tv == 0 and effects == {'harm': F(1, 2), 'benefit': F(-1, 8)}
print('Joint cell order:', cells)
print('Shared joint probabilities:', ', '.join(str(joints['harm'][c]) for c in cells))
print(f'Exact total variation distance: {tv}; opposite causal signs despite identical observational data')
