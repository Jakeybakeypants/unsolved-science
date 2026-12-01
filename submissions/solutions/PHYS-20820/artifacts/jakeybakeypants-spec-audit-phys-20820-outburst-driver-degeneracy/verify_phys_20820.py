from fractions import Fraction as F
from itertools import zip_longest
from math import comb


def poly(*coeffs):
    p = [F(c) for c in coeffs]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return tuple(p) if p else (F(0),)


def add(a, b):
    return poly(*(x + y for x, y in zip_longest(a, b, fillvalue=F(0))))


def neg(p):
    return poly(*(-c for c in p))


def deriv(p):
    return poly(*(i * p[i] for i in range(1, len(p))))


def integ(p, initial=0):
    return poly(initial, *(c / (i + 1) for i, c in enumerate(p)))


def value(p, t):
    t = F(t)
    y = F(0)
    for c in reversed(p):
        y = y * t + c
    return y


def positive_lower_bound(p):
    # On each half, transform t = a + u/2 and use Bernstein coefficients.
    # The Bernstein basis is nonnegative and sums to one on 0 <= u <= 1.
    n = len(p) - 1
    bounds = []
    for a in (F(0), F(1, 2)):
        powers = [sum(p[j] * comb(j, i) * a ** (j - i) * F(1, 2) ** i
                      for j in range(i, n + 1)) for i in range(n + 1)]
        bounds.extend(sum(powers[i] * F(comb(k, i), comb(n, i))
                          for i in range(k + 1)) for k in range(n + 1))
    return min(bounds)


def main():
    # Dimensionless reservoir: M' = S - q, q = k*M, luminosity L = q.
    q = poly(5, 0, 16, -32, 16)
    fluence = value(integ(q), 1)
    supply_a = poly(fluence)
    mass_a = integ(add(supply_a, neg(q)), initial=5)
    mass_b = q
    supply_b = add(deriv(mass_b), q)

    # Check mass balance and recover the entire luminosity polynomial.
    light_a = add(supply_a, neg(deriv(mass_a)))
    light_b = add(supply_b, neg(deriv(mass_b)))
    assert light_a == light_b == q
    assert deriv(mass_a) == add(supply_a, neg(q))
    assert deriv(mass_b) == add(supply_b, neg(q))
    assert value(integ(supply_a), 1) == value(integ(supply_b), 1) == F(83, 15)
    for mass in (mass_a, mass_b):
        assert value(mass, 0) == value(mass, 1) == 5
    bounds = tuple(positive_lower_bound(p) for p in (q, mass_a, mass_b, supply_a, supply_b))
    assert min(bounds) > 0

    # k_A is the rational function q/M_A; k_B is identically one.
    half = F(1, 2)
    quarter = F(1, 4)
    k_a_half = value(light_a, half) / value(mass_a, half)
    k_b_half = value(light_b, half) / value(mass_b, half)
    s_a_quarter = value(supply_a, quarter)
    s_b_quarter = value(supply_b, quarter)
    assert value(light_a, 0) / value(mass_a, 0) == 1
    assert (k_a_half, k_b_half) == (F(6, 5), F(1))
    assert (s_a_quarter, s_b_quarter) == (F(83, 15), F(137, 16))
    print('Exact luminosity difference coefficients:', tuple(map(str, add(light_a, neg(light_b)))))
    print('Shared fluence and cycle-mean supply:', fluence)
    print('Shared initial and final reservoir mass: 5')
    print('Certified positive lower bounds for q, M_A, M_B, S_A, S_B:', tuple(map(str, bounds)))
    print('Drain coefficients at half-cycle (A, B):', k_a_half, k_b_half)
    print('Supply rates at quarter-cycle (A, B):', s_a_quarter, s_b_quarter)


if __name__ == '__main__':
    main()
