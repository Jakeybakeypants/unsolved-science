from fractions import Fraction
from itertools import combinations, product

states = tuple(product((0, 1), repeat=3))
p = Fraction(1, 100)
q = p * p
limit = Fraction(1, 100_000)

def distribution(t):
    mass_per_state = (1 - 3*p + 3*q - t, p - 2*q + t, q - t, t)
    weights = {s: mass_per_state[sum(s)] for s in states}
    assert all(w >= 0 for w in weights.values())
    assert sum(weights.values()) == 1
    return weights

def joint_down(weights, replicas):
    return sum(w for s, w in weights.items() if all(s[i] for i in replicas))

models = [(name, distribution(t)) for name, t in (
    ('lower endpoint', Fraction(0)), ('independent', p**3), ('upper endpoint', q)
)]
decisions = []
for name, weights in models:
    singles = [joint_down(weights, (i,)) for i in range(3)]
    pairs = [joint_down(weights, ij) for ij in combinations(range(3), 2)]
    outage = joint_down(weights, (0, 1, 2))
    assert singles == [p] * 3 and pairs == [q] * 3
    decisions.append(outage <= limit)
    print(f'{name}: single={singles[0]} for every replica; pair={pairs[0]} for every pair; all down={outage}; passes={decisions[-1]}')

assert decisions == [True, True, False]
assert joint_down(models[-1][1], (0, 1, 2)) / p**3 == 100
print(f'Sharp all-down interval: [0, {q}]. Both endpoints are attained, and all-down is a subset of any pair-down event.')
print(f'The exact independence estimate is 100 times smaller than the compatible worst case and reverses the decision at limit {limit}.')
