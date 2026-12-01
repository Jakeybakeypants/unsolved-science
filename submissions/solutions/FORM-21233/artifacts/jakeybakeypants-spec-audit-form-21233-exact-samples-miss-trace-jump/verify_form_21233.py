from fractions import Fraction as Q
from math import prod


def moment(poly, power=0):
    return sum((Q(c, i + power + 1) for i, c in enumerate(poly)), Q(0))


# L(u) is the integral of w times u on the unit interval.
# g=x(1-x), h=x, and D_a u=u'-(g'+a)L(u).
w = (-30, 180, -180)
assert moment(w) == moment(w, 1) == 0
assert moment(w, 1) - moment(w, 2) == 1
norm_w_sq = sum(Q(c * d, i + j + 1) for i, c in enumerate(w)
                for j, d in enumerate(w))
assert norm_w_sq == 180

# D_a u=0 gives u=c+b(g+a*h), with c and b free by the moments.
# D_a^* v=0 gives v=d-e*W, where W is the integral of w from 0.
# Integration by parts gives integral((g'+a)*W)=-1, so a*d=0.
# Since W vanishes at both ends, the doubled trace is
# (c,c+a*b,d,d), with a*d=0, in endpoint coordinates for u and v.
def trace_projection(a):
    z, o, h = Q(0), Q(1), Q(1, 2)
    if a == 0:
        return ((h,h,z,z), (h,h,z,z), (z,z,h,h), (z,z,h,h))
    return ((o,z,z,z), (z,o,z,z), (z,z,z,z), (z,z,z,z))


def gap(p, q):
    d = tuple(tuple(p[i][j] - q[i][j] for j in range(4)) for i in range(4))
    if not any(value for row in d for value in row):
        return 0
    # Difference of orthogonal projections has norm at most one.
    # The unit direction proportional to (1,-1,0,0) attains one.
    v = (1, -1, 0, 0)
    dv = tuple(sum(row[j] * v[j] for j in range(4)) for row in d)
    assert sum(x*x for x in dv) == sum(x*x for x in v)
    return 1


nodes = tuple(Q(i, 16) for i in range(17))
r = Q(1, 3)
assert r not in nodes


def p(t):
    return prod(t - s for s in nodes)


def a_bad(t):
    u = (t - r)**2
    return u / (u + (p(t) / p(r))**2)


good = trace_projection(Q(1))
assert all(a_bad(s) == 1 for s in nodes)
assert all(gap(good, trace_projection(a_bad(s))) == 0 for s in nodes)
print(f'Exact sample check: {len(nodes)} identical operator pairs and trace projections')
assert a_bad(r) == 0
at_r = trace_projection(a_bad(r))
assert sum(good[i][i] for i in range(4)) == sum(at_r[i][i] for i in range(4)) == 2
print(f'At unsampled t={r}: both trace ranks are 2, projector gap={gap(good, at_r)}')
# The doubled operator difference from t=r has L2 norm squared 180*a_bad(t)^2.
# The denominator is positive everywhere, so the operator family is smooth.
# For every t distinct from r the projector gap from r is exactly one.
for k in (12, 20, 28):
    step = Q(1, 2**k)
    a = a_bad(r + step)
    assert a > 0 and norm_w_sq * a*a < step
    assert gap(trace_projection(a), at_r) == 1
    print(f'Distance {step}: squared operator change < {step}; projector jump = 1')
