from itertools import permutations, product


# Basis index a + 2*b denotes X^a Z^b in M_2(R), with
# X = [[0, 1], [1, 0]], Z = [[1, 0], [0, -1]].
# X^2 = Z^2 = I and ZX = -XZ.
def mul(i, j):
    return (-1 if (i & 2) and (j & 1) else 1), i ^ j


def comm_sign(d, e):
    return mul(d, e)[0] * mul(e, d)[0]


def validate(g):
    for d, e in product(range(4), repeat=2):
        s, k = mul(g[d], g[e])
        t, l = mul(g[e], g[d])
        assert k == l == g[d ^ e]
        assert s == comm_sign(d, e) * t


def fixed_label_iso(g, h):
    # Over R the sign of the square of a nonzero vector on a line
    # is invariant under rescaling and under a unital algebra isomorphism.
    if any(mul(g[d], g[d])[0] != mul(h[d], h[d])[0] for d in range(4)):
        return False
    # For equal square signs, certify an isomorphism by finding an
    # explicit signed basis map and checking every product exactly.
    for tail in product((1, -1), repeat=3):
        w = (1,) + tail
        if all(mul(g[d], g[e])[0] * w[d ^ e] ==
               w[d] * w[e] * mul(h[d], h[e])[0]
               for d, e in product(range(4), repeat=2)):
            return True
    raise AssertionError('Expected an explicit fixed-label isomorphism')


gradings = [(0,) + p for p in permutations((1, 2, 3))]
relabels = [p for p in gradings if all(p[d ^ e] == p[d] ^ p[e]
                                       for d, e in product(range(4), repeat=2))]
for g in gradings:
    validate(g)


def class_sizes(equiv):
    pending = list(gradings)
    sizes = []
    while pending:
        first = pending[0]
        rest = [g for g in pending if not equiv(first, g)]
        sizes.append(len(pending) - len(rest))
        pending = rest
    return sorted(sizes)


def relabel_iso(g, h):
    return any(fixed_label_iso(g, tuple(h[p[d]] for d in range(4))) for p in relabels)


fixed = class_sizes(fixed_label_iso)
flexible = class_sizes(relabel_iso)
assert len(relabels) == 6 and fixed == [2, 2, 2] and flexible == [6]
print('All 6 gradings pass the exact grading and the same bicharacter checks.')
print('Degree-preserving real algebra isomorphism: 3 classes, sizes', fixed)
print('Real algebra isomorphism allowing group relabeling: 1 class, sizes', flexible)
print('Merging the three fixed-label classes loses the degree of the line with negative square.')
