from fractions import Fraction
from math import isqrt


def is_prime(n):
    if n < 2:
        return False
    for p in range(2, isqrt(n) + 1):
        if n % p == 0:
            return False
    return True


def coeff(n):
    # Euler-type integer coefficient d(n) = n^2 - 79 n + 1601, always positive
    return n * n - 79 * n + 1601


def libera_coeff(n):
    # Coefficient of the Libera-type integral operator L(f)(z) = (2/z) * int_0^z f(t) dt
    # with f(z) = sum d(n) z^n, i.e. 2*d(n)/(n+1), in exact rational arithmetic.
    return Fraction(2 * coeff(n), n + 1)


def exact_verifier(budget):
    # Mimics an 'exact numeric, zero approximation' adapter: exact checks on a finite set.
    for n in range(budget):
        if not is_prime(coeff(n)):
            return False, n
        if libera_coeff(n) <= 0:
            return False, n
    return True, None


ok, bad = exact_verifier(80)
print('finite exact check n=0..79 passes:', ok, bad)
print('exact rational operator coefficients n=0..3:', [str(libera_coeff(n)) for n in range(4)])

ok2, bad2 = exact_verifier(200)
print('same claim, budget n=0..199 passes:', ok2, 'first counterexample n =', bad2)
print('d(80) =', coeff(80), '= 41^2 =', 41 * 41)

print('RESULT: the universal claim "all d(n) prime" is FALSE, yet a verifier that accepts')
print('any finite exact evaluation (criteria: exact algebraic/numeric verification, zero')
print('approximation) certifies it on n<80. Criteria never fix the claim, function class,')
print('or checked range, so a finite exact pass cannot certify a universal statement.')
