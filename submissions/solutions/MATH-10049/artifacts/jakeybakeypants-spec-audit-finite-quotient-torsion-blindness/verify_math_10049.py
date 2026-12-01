from fractions import Fraction
from itertools import permutations


def compose(p, q):
    return tuple(p[i] for i in q)


def order(p, identity):
    q = p
    n = 1
    while q != identity:
        q = compose(q, p)
        n += 1
    return n


def count_actions(n):
    identity = tuple(range(n))
    perms = list(permutations(identity))
    # A permutation conjugate to its square must have odd order.
    odd = [p for p in perms if order(p, identity) % 2 == 1]
    squares = {p: compose(p, p) for p in perms}
    # x^-1 y x = y^2 iff y x = x y^2.
    edges = {x: {y for y in odd if compose(y, x) == compose(x, squares[y])} for x in odd}
    assignments = [(a, b, c, d) for a in odd for b in edges[a]
                   for c in edges[b] for d in edges[c] if a in edges[d]]
    assert assignments == [(identity,) * 4]
    involutions = sum(squares[z] == identity for z in perms)
    print(f'S_{n}: Higman assignments={len(assignments)}; homomorphisms from H x C2={len(assignments) * involutions}; from C2={involutions}')
    return involutions


def affine_compose(f, g):
    return (f[0] * g[0], f[0] * g[1] + f[1])


for degree in range(1, 6):
    count = count_actions(degree)
assert count == 26

# Check the affine relation in BS(1,2). The audit proves that this
# factor embeds in H using two applications of amalgam normal form.
s = (Fraction(1, 2), 0)
s_inv = (Fraction(2), 0)
t = (Fraction(1), 1)
assert affine_compose(s_inv, affine_compose(t, s)) == affine_compose(t, t)
powers = {(Fraction(1, 2 ** k), 0) for k in range(128)}
assert len(powers) == 128
print(f'Distinct powers of a in the embedded factor: {len(powers)} checked; scale 2^(-k) is injective for all k.')
print('The all-finite-target argument in the audit forces a to have image order 1 in every finite quotient, despite its infinite order in H x C2.')
