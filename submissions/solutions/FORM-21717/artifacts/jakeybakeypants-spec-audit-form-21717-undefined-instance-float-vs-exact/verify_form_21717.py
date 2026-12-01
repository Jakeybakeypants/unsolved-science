from fractions import Fraction

# FORM-21717 audit: the spec says 'exact algebraic/numeric verification with zero
# approximation' but never fixes the number system, predicate, or instance.
# Robustness of geometric algorithms is exactly the issue that float and exact
# arithmetic give different answers on the same input. We show that a float
# 'numeric verifier' and an exact verifier disagree on the orientation
# predicate, which is the core primitive of the topic.

U = 2.0 ** -53  # spacing of doubles in [0.5, 1)


def orient_float(a, b, c):
    d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return (d > 0) - (d < 0)


def orient_exact(a, b, c):
    A = [Fraction(x) for x in a]
    B = [Fraction(x) for x in b]
    C = [Fraction(x) for x in c]
    d = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
    return (d > 0) - (d < 0)


b = (12.0, 12.0)
c = (24.0, 24.0)
N = 128
total = wrong = opposite = false_collinear = 0
for k in range(N):
    for j in range(N):
        a = (0.5 + k * U, 0.5 + j * U)
        sf = orient_float(a, b, c)
        se = orient_exact(a, b, c)
        # analytic ground truth: orientation sign = sign(j - k)
        truth = (j > k) - (j < k)
        assert se == truth
        total += 1
        if sf != se:
            wrong += 1
            if sf * se == -1:
                opposite += 1
            if sf == 0 and se != 0:
                false_collinear += 1

print('instances tested:', total)
print('float orientation disagrees with exact:', wrong)
print('  of which float says collinear but points are not:', false_collinear)
print('  of which float gives the opposite sign:', opposite)
assert wrong > 0
assert false_collinear > 0

# Example of a 'certificate' a float-based numeric verifier would accept:
k, j = 0, 100
a = (0.5 + k * U, 0.5 + j * U)
print('example a =', a, 'float sign =', orient_float(a, b, c),
      'exact sign =', orient_exact(a, b, c))
print('Float verifier accepts a false collinearity claim; exact one rejects.')
print('Spec fixes no instance, predicate, or number system, so the')
print('exact_numeric_verifier outcome depends on unstated implementation choices.')
