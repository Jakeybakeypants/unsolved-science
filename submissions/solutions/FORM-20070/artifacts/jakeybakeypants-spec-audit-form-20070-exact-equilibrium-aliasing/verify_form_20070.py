from fractions import Fraction as Q


def normalized_force(s, n, q1, q2):
    # Evaluate F(r)/r exactly at the positive root r, with s = r*r.
    # The roots are (-r, r) for degree 2 and (-r, 0, r) for degree 3.
    # Each root carries unit charge, and q1 and q2 are per-pole charges.
    if n == 2:
        mobile = Q(1, 2) / s
    elif n == 3:
        mobile = Q(3, 2) / s
    else:
        raise ValueError('Only degrees 2 and 3 are used in this test')
    return mobile + 2 * q1 / (s - 1) + 2 * q2 / (s - 4)


reference = (Q(3, 4), Q(0))
alternative = (Q(1, 2), Q(5, 4))
assert all(q > 0 for q in alternative)
assert reference != alternative
assert 5 * reference[0] + reference[1] == Q(15, 4)
assert 5 * alternative[0] + alternative[1] == Q(15, 4)

# The monic Chebyshev polynomials of the second kind at degrees 2 and 3
# are x^2 - 1/4 and x*(x^2 - 1/2). Reflection gives the negative-root
# force from the positive-root force, and the force at zero cancels.
for n, s, expected in [(2, Q(1, 4), Q(0)), (3, Q(1, 2), Q(2, 7))]:
    ref_residual = normalized_force(s, n, *reference)
    alt_residual = normalized_force(s, n, *alternative)
    assert ref_residual == 0
    assert alt_residual == expected
    print(f'Degree {n}: exact F(r)/r, reference={ref_residual}, alternative={alt_residual}')

print('Degree-2 zero forces impose just 5*q1 + q2 = 15/4: rank 1 for 2 unknown charges.')
print('At degree 3 the alternative fails at both nonzero roots despite its exact degree-2 fit.')
