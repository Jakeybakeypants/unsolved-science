from fractions import Fraction
import itertools

# Neutrosophic ring Z(I): elements a+bI with I^2 = I (one common convention).
def add(x, y):
    return (x[0] + y[0], x[1] + y[1])

def mul(x, y):
    a, b = x
    c, d = y
    # (a+bI)(c+dI) = ac + (ad + bc + bd) I
    return (a * c, a * d + b * c + b * d)

# Exact isomorphism Z(I) -> Z x Z, a+bI -> (a, a+b)
def phi(x):
    return (x[0], x[0] + x[1])

R = range(-6, 7)
elems = [(a, b) for a in R for b in R]
ok = 0
for x, y in itertools.product(elems[:60], elems[60:120]):
    px, py = phi(x), phi(y)
    assert phi(add(x, y)) == (px[0] + py[0], px[1] + py[1])
    assert phi(mul(x, y)) == (px[0] * py[0], px[1] * py[1])
    ok += 1
print('exact ring isomorphism Z(I) ~ Z x Z checked on', ok, 'pairs')

# Zero divisors: I*(1-I) = 0 so Z(I) is not a domain / number-theoretic field-like object
I = (0, 1)
one_minus_I = (1, -1)
print('I*(1-I) =', mul(I, one_minus_I), '(zero divisor, nonzero factors)')

# Vacuous-verifier demonstration: the catalog criterion is 'exact algebraic/numeric
# verification with zero approximation'. No target claim is specified, so any
# trivially true exact identity satisfies it.
trivial_claims = [
    ('1+1==2', Fraction(1) + Fraction(1) == Fraction(2)),
    ('I*I==I in Z(I)', mul(I, I) == I),
    ('0==0', Fraction(0) == Fraction(0)),
]
for name, passed in trivial_claims:
    print('trivial exact claim', name, '-> PASS' if passed else '-> FAIL')
print('All', sum(p for _, p in trivial_claims), 'of', len(trivial_claims),
      'trivial claims pass the stated criterion; it cannot distinguish them from a real result.')
print('Also: structure is a product ring Z x Z, i.e. algebra, not Number Theory subfield.')
