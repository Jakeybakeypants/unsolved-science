from fractions import Fraction
from math import comb


def gasket_moments(limit):
    # Horizontal coordinate of the equal-weight Sierpinski gasket.
    # The projected maps are x -> (x + digit) / 2.
    moments = [Fraction(1)]
    for k in range(1, limit + 1):
        lower = sum(comb(k, j) * moments[j] * sum(digit ** (k - j) for digit in (-1, 0, 1)) for j in range(k))
        moments.append(lower / (3 * (2 ** k - 1)))
    return moments


def inner(p, q, moments):
    return sum(a * b * moments[i + j] for i, a in enumerate(p) for j, b in enumerate(q))


def monic_basis(moments, max_degree):
    basis = []
    for n in range(max_degree + 1):
        p = [Fraction(0)] * n + [Fraction(1)]
        for q, norm_sq in basis:
            factor = inner(p, q, moments) / norm_sq
            for j, coefficient in enumerate(q):
                p[j] -= factor * coefficient
        norm_sq = inner(p, p, moments)
        assert norm_sq > 0
        basis.append((tuple(p), norm_sq))
    return basis


for cutoff in (2, 4, 6):
    d = 2 * cutoff + 2
    moments = gasket_moments(2 * d)
    p, p_norm_sq = monic_basis(moments, d)[d]
    epsilon = Fraction(1, 2) / sum(abs(a) for a in p)
    # Since |x| <= 1, the density 1 + epsilon * p(x) is between 1/2 and 3/2.
    tilted = [moments[k] + epsilon * inner(p, [Fraction(0)] * k + [Fraction(1)], moments) for k in range(d + 1)]
    assert tilted[:d] == moments[:d]
    assert tilted[0] == 1
    assert tilted[d] - moments[d] == epsilon * p_norm_sq > 0
    canonical = monic_basis(moments, cutoff + 1)
    alternate = monic_basis(tilted, cutoff + 1)
    assert canonical[:cutoff + 1] == alternate[:cutoff + 1]
    assert canonical[cutoff + 1][0] == alternate[cutoff + 1][0]
    beta = canonical[cutoff + 1][1] / canonical[cutoff][1]
    beta_alt = alternate[cutoff + 1][1] / alternate[cutoff][1]
    gap = beta_alt - beta
    assert gap == epsilon * p_norm_sq / canonical[cutoff][1] > 0
    print(f'N={cutoff}: moments m_0 through m_{d - 1} match exactly')
    print(f'  All {cutoff + 1} monic polynomials and squared norms through degree {cutoff} match exactly')
    print(f'  Canonical beta_{cutoff + 1}={beta}; alternate beta_{cutoff + 1}={beta_alt}')
    print(f'  Exact nonzero recurrence-coefficient gap: {gap}')