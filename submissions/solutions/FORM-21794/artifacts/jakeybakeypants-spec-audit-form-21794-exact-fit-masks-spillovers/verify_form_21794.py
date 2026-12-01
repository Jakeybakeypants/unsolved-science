from fractions import Fraction as F


def clip01(x):
    return max(F(0), min(F(1), x))


def equilibrium(price, peer_effect, seeded=F(0)):
    # A random share seeded adopts by design. Other users adopt when
    # their uniform threshold on [0, 1 + peer_effect] is met.
    b, s = peer_effect, seeded
    a = F(1) - price
    slope_bound = (1 - s) * b / (1 + b)
    assert 0 <= slope_bound < 1
    interior = (s * (1 + b) + (1 - s) * a) / (1 + s * b)
    q = max(s, min(F(1), interior))
    assert q == s + (1 - s) * clip01((a + b * q) / (1 + b))
    return q


models = (F(0), F(3))
prices = [F(k, 100) for k in range(-100, 201)]
errors = [max(abs(equilibrium(p, b) - clip01(1 - p)) for p in prices) for b in models]
assert errors == [0, 0]
print(f'Maximum exact price-curve residuals over {len(prices)} prices: {errors[0]}, {errors[1]}')

price, seeded, target = F(1, 2), F(1, 5), F(7, 10)
baseline = [equilibrium(price, b) for b in models]
policy = [equilibrium(price, b, seeded) for b in models]
gains = [q - q0 for q, q0 in zip(policy, baseline)]
assert baseline == [F(1, 2), F(1, 2)]
assert policy == [F(3, 5), F(3, 4)]
assert policy[0] < target < policy[1]
print(f'Baseline adoption: {baseline[0]}, {baseline[1]}')
print(f'Adoption after randomly enrolling 1/5 of users: {policy[0]}, {policy[1]}')
print(f'Adoption gains: {gains[0]}, {gains[1]}; policy prediction gap: {policy[1] - policy[0]}')
print(f'Meets the illustrative {target} adoption target: {policy[0] >= target}, {policy[1] >= target}')
