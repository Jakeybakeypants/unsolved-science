from itertools import product


def residuals(elements, le, mul):
    def greatest(candidates):
        winners = [u for u in candidates if all(le(v, u) for v in candidates)]
        assert len(winners) == 1
        return winners[0]

    left = {}
    right = {}
    for x, y in product(elements, repeat=2):
        left[x, y] = greatest([t for t in elements if le(mul(t, x), y)])
        right[x, y] = greatest([t for t in elements if le(mul(x, t), y)])
    return left, right


def audit(label, elements, one, le, mul):
    left, right = residuals(elements, le, mul)
    pairs = list(product(elements, repeat=2))
    for x, y in pairs:
        assert (left[x, y] == one) == le(x, y) == (right[x, y] == one)
        assert not (le(x, y) and le(y, x)) or x == y
    for x in elements:
        assert left[one, x] == right[one, x] == x
        assert left[x, one] == right[x, one] == one
    for x, y, z in product(elements, repeat=3):
        assert right[left[x, y], right[left[y, z], left[x, z]]] == one
        assert left[right[x, y], left[right[y, z], right[x, z]]] == one

    valid = 0
    mismatches = 0
    for grades in product(range(3), repeat=len(elements)):
        mu = dict(zip(elements, grades))
        if mu[one] != max(grades):
            continue
        if any(mu[y] < min(mu[x], mu[arrow[x, y]])
               for arrow in (left, right) for x, y in pairs):
            continue
        valid += 1
        mismatches += sum(mu[left[x, y]] != mu[right[x, y]] for x, y in pairs)
    print(f'{label}: {3 ** len(elements)} assignments, {valid} fuzzy filters, '
          f'{mismatches} filter/pair violations of residual-grade equality')
    return left, right, valid, mismatches


chain = tuple(range(5))
_, _, chain_filters, chain_violations = audit(
    'Five-element Lukasiewicz chain', chain, 4,
    lambda x, y: x <= y, lambda x, y: max(0, x + y - 4))
assert chain_filters > 0 and chain_violations == 0

# All order-preserving contractive self-maps of the three-element chain.
# Composition applies the right map first. The order is pointwise.
maps = tuple(f for f in product(range(3), repeat=3)
             if f[0] <= f[1] <= f[2] and all(f[i] <= i for i in range(3)))
zero, b, c, one = (0, 0, 0), (0, 0, 2), (0, 1, 1), (0, 1, 2)
assert len(maps) == len(chain) == 5
left, right, _, map_violations = audit(
    'Five-element map algebra', maps, one,
    lambda f, g: all(u <= v for u, v in zip(f, g)),
    lambda f, g: tuple(f[g[i]] for i in range(3)))
assert map_violations > 0
mu = {f: 2 if f == one else 1 if f == b else 0 for f in maps}
assert mu[one] == max(mu.values())
assert all(mu[y] >= min(mu[x], mu[arrow[x, y]])
           for arrow in (left, right) for x, y in product(maps, repeat=2))
assert left[c, zero] == b and right[c, zero] == zero
assert mu[left[c, zero]] == 1 and mu[right[c, zero]] == 0
print('Exact witness: valid fuzzy filter with left residual grade 1/2 and right residual grade 0.')
