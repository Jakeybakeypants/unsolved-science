from fractions import Fraction as F
from itertools import product


def evaluate(confounded):
    joint = {(a, y): F(0) for a, y in product(range(2), repeat=2)}
    intervention = [F(0), F(0)]
    for u in range(2):
        adoption = F(1 + 8 * u, 10) if confounded else F(1, 2)
        for a in range(2):
            outcome = F(19 + 50 * u - 8 * a, 80) if confounded else F(3 + 4 * a, 10)
            assert 0 < outcome < 1
            exposure_weight = adoption if a else 1 - adoption
            joint[a, 1] += exposure_weight * outcome / 2
            joint[a, 0] += exposure_weight * (1 - outcome) / 2
            intervention[a] += outcome / 2
    observed = [joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in range(2)]
    return joint, observed[1] - observed[0], intervention[1] - intervention[0]


randomized = evaluate(False)
confounded = evaluate(True)
assert randomized[0] == confounded[0]
assert randomized[1] == confounded[1] == F(2, 5)
assert randomized[2] == F(2, 5)
assert confounded[2] == F(-1, 10)
print('Shared exact joint probabilities for (realignment, improvement):')
for cell, probability in randomized[0].items():
    print(f'  {cell}: {probability}')
print(f'Shared observational risk difference: {randomized[1]:+.1%}')
print(f'Causal risk difference in randomized world: {randomized[2]:+.1%}')
print(f'Causal risk difference in confounded world: {confounded[2]:+.1%}')
