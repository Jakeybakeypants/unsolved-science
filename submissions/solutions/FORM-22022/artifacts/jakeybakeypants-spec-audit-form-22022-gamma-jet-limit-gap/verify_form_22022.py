from fractions import Fraction
from math import factorial


def residual(f, g, n):
    previous = g[n - 1] if n else Fraction(0)
    return n * n * g[n] - previous + 2 * n * f[n]


def audit(n_terms):
    # Compute through twice the cutoff, including the first two perturbation terms.
    degree = 2 * n_terms
    f = [Fraction(1, factorial(n) ** 2) for n in range(degree + 1)]
    harmonic = Fraction(0)
    g = []
    for n, coefficient in enumerate(f):
        if n:
            harmonic += Fraction(1, n)
        g.append(-2 * harmonic * coefficient)

    # Add F(x) times the Taylor series of 1 - exp(-x**n_terms).
    forged = g.copy()
    for n in range(degree + 1):
        for k in range(1, n // n_terms + 1):
            forged[n] += Fraction((-1) ** (k + 1), factorial(k)) * f[n - k * n_terms]

    assert all(residual(f, g, n) == 0 for n in range(degree + 1))
    assert forged[:n_terms] == g[:n_terms]
    assert all(residual(f, forged, n) == 0 for n in range(n_terms))
    first_bad = residual(f, forged, n_terms)
    assert first_bad == n_terms ** 2

    # At x=2, exp(-2**N) < 2**(-2**N), since exp(1) > 1 + 1.
    # F is positive on the positive real axis, so it cancels in the ratio gap.
    print(f'N={n_terms}: {n_terms} exact coefficients and ODE residuals agree; '
          f'first unchecked residual = {first_bad}')
    print(f'  Normalized ratio gap at x=2 is greater than 1 - 2^(-{2 ** n_terms})')
    print('  Exact limiting ratio gap as x tends to positive infinity: +1')


if __name__ == '__main__':
    for cutoff in (4, 16, 64):
        audit(cutoff)
