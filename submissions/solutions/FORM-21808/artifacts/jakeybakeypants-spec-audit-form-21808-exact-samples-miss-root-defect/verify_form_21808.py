from fractions import Fraction as Q


def root(x):
    if x <= Q(1, 2):
        return Q(1, 8) + Q(7, 4) * x
    return Q(9, 8) - x / 4


def target(x):
    return root(root(x))


n = 4096
width = Q(1, n)
mid = width / 2


def candidate(x):
    bump = max(Q(0), min(x, width - x)) / 2
    return root(x) + bump


# Both maps are continuous self-maps with one strict turning point.
# The changed slopes are 9/4 and 5/4, both positive.
assert Q(7, 4) + Q(1, 2) == Q(9, 4)
assert Q(7, 4) - Q(1, 2) == Q(5, 4)
assert width < root(Q(0))

# The turning point and its first two preimages are distinct.
# After three iterates the whole image lies above the turning point,
# and that image stays on the decreasing branch thereafter.
c = Q(1, 2)
p = Q(3, 14)
q = Q(5, 98)
assert 0 < q < p < c < 1
assert root(p) == c and root(q) == p
lower = root(root(root(Q(0))))
assert lower > c and root(Q(1)) >= lower
print('Target turning counts for powers 1, 2, 3: 2, 3, 3; height = 2')

samples = [Q(i, n) for i in range(n + 1)]
for x in samples:
    assert candidate(x) == root(x)
    assert candidate(candidate(x)) == target(x)
print(f'Exact grid checks passed: {len(samples)}/{len(samples)}')

assert width < root(mid) < candidate(mid) < c
expected = target(mid)
actual = candidate(candidate(mid))
residual = actual - expected
assert residual == Q(7, 16 * n)
print(f'Off-grid x = {mid}: target = {expected}, candidate squared = {actual}')
print(f'Exact nonzero residual: {residual}')
