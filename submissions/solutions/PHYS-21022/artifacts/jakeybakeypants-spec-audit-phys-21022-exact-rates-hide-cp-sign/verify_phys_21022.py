from fractions import Fraction as F

# Two rescattering channels with equal phase-space normalization.
# U has diagonal entries c and off-diagonal entries i*s.
# The bare source is (1, i*r) for D and (1, -i*r) for its CP conjugate.
c, s, r = F(4, 5), F(3, 5), F(1, 10)
assert c*c + s*s == 1


def rates(strong_sign, weak_sign):
    # The first amplitude is real; the second is purely imaginary.
    t, q = strong_sign * s, weak_sign * r
    return ((c - t*q)**2, (t + c*q)**2)


def observables(strong_sign):
    d, dbar = rates(strong_sign, 1), rates(strong_sign, -1)
    assert sum(d) == sum(dbar) == 1 + r*r
    averages = tuple((x + y)/2 for x, y in zip(d, dbar))
    asymmetries = tuple((x - y)/(x + y) for x, y in zip(d, dbar))
    return averages, asymmetries


avg_a, cp_a = observables(1)
avg_b, cp_b = observables(-1)
assert avg_a == avg_b == (F(1609, 2500), F(916, 2500))
assert cp_a == (F(-240, 1609), F(60, 229))
assert cp_b == tuple(-x for x in cp_a)
print('Exact total rate for either flavor in either model:', 1 + r*r)
for k, (avg, a, b) in enumerate(zip(avg_a, cp_a, cp_b), 1):
    print(f'Channel {k}: identical CP-averaged rate {avg}; direct CP asymmetries {a} versus {b}')
print('Exact separation in channel 1 direct CP asymmetry:', abs(cp_a[0] - cp_b[0]))
print('This is an identifiability counterexample, not a test of a deployed verifier.')
