from fractions import Fraction as F


def derivative(p):
    return [i * p[i] for i in range(1, len(p))]


def value_at_one(p):
    return sum(p)


def interior_norm_squared(p):
    return sum(a * b / (i + j + 1)
               for i, a in enumerate(p) for j, b in enumerate(p))


def audit(strength):
    # On [0, 1], u = r times [1 + (1-x)(15-7x)/8 + strength*(1-x)^3], x=r^2.
    # The bracket is at least 1 for nonnegative strength, so u has no interior nodes.
    p = [F(0), F(23, 8) + strength, F(0), F(-11, 4) - 3*strength,
         F(0), F(7, 8) + 3*strength, F(0), -strength]
    dp = derivative(p)
    ddp = derivative(dp)
    # For r >= 1, u = exp(-(r-1)); match its first two derivatives exactly.
    assert (value_at_one(p), value_at_one(dp), value_at_one(ddp)) == (1, -1, 1)
    # V = u''/u - 1 on (0, 1), and 0 outside. Hence -u'' + Vu = -u.
    # Odd powers and a positive linear coefficient give a finite limit at r=0.
    assert all(p[i] == 0 for i in range(0, len(p), 2)) and p[1] > 0
    v_at_zero = 6 * p[3] / p[1] - 1
    # The unnormalized exterior squared norm is exactly 1/2.
    norm_squared = interior_norm_squared(p) + F(1, 2)
    tail_coefficient_squared = 1 / norm_squared
    return v_at_zero, tail_coefficient_squared


v0, a0_sq = audit(F(0))
v1, a1_sq = audit(F(10))
ratio = a0_sq / a1_sq
assert v0 != v1 and ratio > 2
print('Both cases: eigenenergy = -1, potential = 0 for r >= 1, normalized squared norm = 1')
print(f'Potential limits at the origin: {v0} versus {v1}')
print(f'Exact normalized tail coefficient squared: {a0_sq} versus {a1_sq}')
print(f'Exact ratio: {ratio} = {float(ratio):.6f} (decimal for display only)')
