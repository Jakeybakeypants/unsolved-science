from fractions import Fraction

# FORM-20501: the catalog entry names no concrete conjecture, no horizon, and no
# bound. The criteria accept 'exact algebraic/numeric verification with zero
# approximation'. Any finite exact orbit check can be passed by a system whose
# conjecture is false, as shown by this three-dimensional rational map.

def T(s):
    x, y, z = s
    return (x + z, y, z)  # polynomial, hence rational, 3D system

def exact_bounded_check(s0, horizon, bound):
    s = s0
    for n in range(horizon):
        if abs(s[0]) > bound:
            return False, n
        s = T(s)
    return True, horizon

s0 = (Fraction(0), Fraction(1, 2), Fraction(1, 10**6))

# Check the 'every orbit is bounded by 1' conjecture with exact Fractions
# (zero approximation, as the criteria demand).
ok, n = exact_bounded_check(s0, 100000, Fraction(1))
print('exact Fraction check, horizon=1e5, bound=1 ->', ok, 'steps checked:', n)

# The same conjecture is false: x_n = n/1e6 exceeds 1 at n = 1e6 + 1.
x = s0[0]
first_violation = 10**6 + 1
x_viol = s0[0] + first_violation * s0[2]
print('closed form x_n = n*z at n=1e6+1 :', x_viol, '> 1 ->', x_viol > 1)

# A longer horizon exposes it, so the verdict depends only on an unspecified horizon.
ok2, n2 = exact_bounded_check(s0, 1100000, Fraction(1))
print('exact check, horizon=1.1e6 ->', ok2, 'first violation at step', n2)

# Rational (not integer) data also means a 'numeric' verifier has no stated
# denominator or height limit, so the exactness requirement is underdetermined.
print('PROOF: identical system+initial state is certified at horizon 1e5 and refuted at 1.1e6;')
print('without a fixed conjecture and horizon, the exact_numeric_verifier cannot be sound.')
