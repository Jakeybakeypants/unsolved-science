from fractions import Fraction as Q

N = 64
M = 16
KINDS = ('finite', 'countable', 'continuum')


def distance_to_integer(a):
    r = a - a.numerator // a.denominator
    return min(r, 1 - r)


def forcing(a, kind):
    if a <= N or kind == 'countable':
        g = distance_to_integer(a)
    elif kind == 'finite':
        g = min(a - N, Q(1, 2))
    else:
        g = Q(0)
    return 2 * a + g


def bvp_residual(a, kind):
    # Dirichlet boundary values on the time scale {0, 1, 2}.
    y0, y1, y2 = Q(0), a, Q(0)
    return -y2 + 2 * y1 - y0 - forcing(y1, kind)


local = [Q(k, M) for k in range(1, N * M + 1)]
traces = [[bvp_residual(a, kind) for a in local] for kind in KINDS]
assert traces[0] == traces[1] == traces[2]
assert [a for a, r in zip(local, traces[0]) if r == 0] == list(range(1, N + 1))
print(f'Identical exact residuals at {len(local)} grid points; {N} distinct exact positive solutions in each trace.')

wide = [Q(k, M) for k in range(1, 2 * N * M + 1)]
counts = [sum(bvp_residual(a, kind) == 0 for a in wide) for kind in KINDS]
assert counts == [N, 2 * N, N + N * M]
for kind, count in zip(KINDS, counts):
    print(f'{kind}: {count} exact positive solutions on the extended grid')

assert [bvp_residual(Q(N + 1), kind) for kind in KINDS] == [-Q(1, 2), Q(0), Q(0)]
assert [bvp_residual(N + Q(1, 2), kind) for kind in KINDS] == [-Q(1, 2), -Q(1, 2), Q(0)]
print('Global cardinalities follow from the formulas, not grid extrapolation:')
print('On 0 < a <= 64, distance to the integers vanishes exactly at 1 through 64.')
print('Above 64, the finite gap is strictly positive, the countable gap vanishes exactly at integers, and the continuum gap is identically zero.')
print('Every positive amplitude gives exactly one Dirichlet candidate (0, a, 0).')
