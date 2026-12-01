from fractions import Fraction as F


def scale(a, c):
    return tuple(c * x for x in a)


def mul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return tuple(out)


def integral(a):
    return (F(0),) + tuple(F(x) / (i + 1) for i, x in enumerate(a))


def derivative(a):
    return tuple(i * a[i] for i in range(1, len(a)))


def star(k):
    # Coefficients are in ascending powers of r. Set G = M = R = 1.
    # q = 4*pi*rho, p = 4*pi*P, and m is enclosed mass.
    q = (F(1),)
    for _ in range(k):
        q = mul(q, (1, 0, -1))
    q = scale(q, 1 / sum(integral((0, 0) + q)))
    m = integral((0, 0) + q)
    qm = mul(q, m)
    assert all(x == 0 for x in qm[:3])
    primitive = integral(qm[2:])
    p = (sum(primitive),) + scale(primitive[1:], -1)

    # These are coefficient identities, not residuals sampled on a grid.
    assert derivative(m) == (0, 0) + q
    assert (0, 0) + derivative(p) == scale(qm, -1)
    assert m[0] == 0 and sum(m) == 1
    assert sum(q) == 0 and sum(p) == 0
    assert q[0] > 0 and p[0] > 0
    assert derivative(q)[0] == derivative(p)[0] == 0
    # The asserted identities and q = q(0)*(1-r*r)**k imply
    # m > 0 in the interior, so p decreases to zero and is positive inside.
    inertia = F(2, 3) * sum(integral((0, 0, 0, 0) + q))
    print(f'k={k}: M=R=1, q(1)=p(1)=0, exact equilibrium residuals=0, I/(M*R^2)={inertia}')
    return inertia


print('Exact-arithmetic specification witness; not a run of the pending adapter.')
a, b = star(1), star(2)
assert (a, b, a - b) == (F(2, 7), F(2, 9), F(4, 63))
print(f'Same mass, radius, and equilibrium conditions; exact inertia gap = {a - b}.')
