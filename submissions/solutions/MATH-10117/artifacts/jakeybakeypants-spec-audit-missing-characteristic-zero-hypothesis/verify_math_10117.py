from itertools import product
from math import comb, factorial

P = 3


def add(a, b, scale=1):
    out = dict(a)
    for key, value in b.items():
        out[key] = (out.get(key, 0) + scale * value) % P
        if out[key] == 0:
            del out[key]
    return out


def mul(a, b):
    # PBW monomials x^u d^v, with [d_i, x_j] = delta_ij.
    out = {}
    for (u, v), ca in a.items():
        for (w, z), cb in b.items():
            for k in product(*(range(min(vi, wi) + 1) for vi, wi in zip(v, w))):
                c = ca * cb
                for vi, wi, ki in zip(v, w, k):
                    c *= comb(vi, ki) * comb(wi, ki) * factorial(ki)
                key = (tuple(ui + wi - ki for ui, wi, ki in zip(u, w, k)),
                       tuple(vi + zi - ki for vi, zi, ki in zip(v, z, k)))
                out = add(out, {key: c})
    return out


def comm(a, b):
    return add(mul(a, b), mul(b, a), -1)


for n in (1, 2):
    zero = (0,) * n
    one = {(zero, zero): 1}
    units = [tuple(int(i == j) for j in range(n)) for i in range(n)]
    xs = [{(e, zero): 1} for e in units]
    ds = [{(zero, e): 1} for e in units]
    xs[0] = add(xs[0], {((P,) + zero[1:], zero): 1})
    checks = 0
    for i, j in product(range(n), repeat=2):
        assert comm(ds[i], xs[j]) == (one if i == j else {})
        assert comm(xs[i], xs[j]) == {}
        assert comm(ds[i], ds[j]) == {}
        checks += 3
    print(f'A_{n}(F_{P}): {checks}/{checks} defining commutator checks passed')

    # In normal order, substitution does not move any d past an x.
    # Group any nonzero input by x_1 exponent m, with PBW coefficients
    # independent of x_1. Its top group keeps its nonzero coefficient
    # and changes exponent m to P*m; all lower groups have lower degree.
    # Thus a preimage of x_1 would require a nonnegative integer m with P*m=1.
    target_degree = 1
    quotient, remainder = divmod(target_degree, P)
    assert remainder != 0
    print(f'  Every nonzero image has x_1 degree {P}*m (m >= 0); x_1 has degree {target_degree} = {P}*{quotient} + {remainder}. No preimage.')
