from collections import Counter
from fractions import Fraction
from itertools import combinations, product

# Eight equal-mass halos on one radial shell. Each occupied halo
# hosts one central galaxy of unit luminosity and no satellites.
halos = tuple(product((-1, 1), repeat=3))
face = frozenset(p for p in halos if p[2] == 1)
tetrahedron = frozenset(p for p in halos if p[0] * p[1] * p[2] == 1)


def exact_marginals(sample):
    return (
        len(sample),
        Counter(int(p in sample) for p in halos),
        Counter(sum(x * x for x in p) for p in sample),
        Counter({1: len(sample)}),
    )


def close_pairs(sample):
    # Squared chord length 4 on the radius-squared 3 shell
    # is equivalent to an angular separation with cosine 1/3.
    return sum(
        sum((a - b) ** 2 for a, b in zip(p, q)) == 4
        for p, q in combinations(sample, 2)
    )


assert exact_marginals(face) == exact_marginals(tetrahedron)
counts = tuple(close_pairs(s) for s in (face, tetrahedron))
assert counts == (4, 0)
controls = tuple(combinations(halos, 4))
reference = Fraction(sum(close_pairs(s) for s in controls), len(controls))
contrast = tuple(Fraction(n) / reference - 1 for n in counts)
assert reference == Fraction(18, 7)
assert contrast == (Fraction(5, 9), Fraction(-1))
print('Exact marginal match: galaxy count, occupancy histogram, radial shell histogram, luminosity histogram')
print(f'Close pairs at angular cosine 1/3: face={counts[0]}, tetrahedron={counts[1]}')
print(f'Uniform four-of-eight control over {len(controls)} selections: expected close pairs={reference}')
print(f'Exact pair excess relative to that control: face={contrast[0]}, tetrahedron={contrast[1]}')
