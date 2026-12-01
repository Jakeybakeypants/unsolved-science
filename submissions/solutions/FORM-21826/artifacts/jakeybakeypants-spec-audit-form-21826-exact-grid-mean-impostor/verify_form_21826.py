from fractions import Fraction as Q
from functools import cache
from itertools import product

N = 16
grid = tuple(Q(k, N) for k in range(N + 1))
u, v, z = Q(1, 32), Q(3, 32), Q(1, 4)

@cache
def vanishing(t):
    value = Q(1)
    for node in grid:
        value *= t - node
    return value

normalizer = ((u - v) * vanishing(u) * vanishing(v)) ** 2
assert normalizer > 0

@cache
def candidate(x, y):
    lo = min(x, y)
    bump = ((x - y) * vanishing(x) * vanishing(y)) ** 2
    return lo + (1 - lo) * bump / (normalizer + bump)

pair_count = 0
for x, y in product(grid, repeat=2):
    out = candidate(x, y)
    assert min(x, y) <= out <= max(x, y)
    assert out == min(x, y)
    pair_count += 1

triple_count = 0
for x, y, t in product(grid, repeat=3):
    assert candidate(candidate(x, y), t) == candidate(x, candidate(y, t))
    triple_count += 1

out = candidate(u, v)
excess = out - max(u, v)
left = candidate(out, z)
right = candidate(u, candidate(v, z))
assert out == Q(33, 64)
assert excess == Q(27, 64)
assert (left, right) == (Q(1, 4), Q(33, 64))
print(f'Exact agreement with min and internality: {pair_count}/{pair_count} grid pairs')
print(f'Exact full-associativity checks: {triple_count}/{triple_count} grid triples')
print(f'Off-grid input ({u}, {v}): output {out}, allowed upper bound {v}, excess {excess}')
print(f'Off-grid full-associativity check: left {left}, right {right}')