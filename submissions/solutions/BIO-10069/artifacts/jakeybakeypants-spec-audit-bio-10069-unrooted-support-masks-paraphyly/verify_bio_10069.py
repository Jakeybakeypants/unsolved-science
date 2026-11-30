from fractions import Fraction
from itertools import product

# X: Xenacoelomorpha; A: Ambulacraria; C: Chordata; P: Protostomia.
TAXA = ('X', 'A', 'C', 'P')
BASE = (('U', 'X'), ('U', 'A'), ('V', 'C'), ('V', 'P'), ('U', 'V'))
HALF = Fraction(1, 10)
FULL = 2 * HALF * (1 - HALF)


def distribution(edges, root_edge):
    assert root_edge in edges
    a, b = root_edge
    weighted = [(i, j, FULL) for i, j in edges if (i, j) != root_edge]
    weighted += [('R', a, HALF), ('R', b, HALF)]
    probs = {}
    for observed in product((0, 1), repeat=4):
        states = dict(zip(TAXA, observed))
        total = Fraction(0)
        for hidden in product((0, 1), repeat=3):
            states.update(zip(('U', 'V', 'R'), hidden))
            p = Fraction(1, 2)
            for i, j, flip in weighted:
                p *= (1 - flip) if states[i] == states[j] else flip
            total += p
        probs[observed] = total
    assert sum(probs.values()) == 1
    return probs


def tv(p, q):
    return sum(abs(p[k] - q[k]) for k in p) / 2


monophyly = distribution(BASE, ('V', 'P'))  # (P,(C,(X,A)))
paraphyly = distribution(BASE, ('U', 'V'))  # ((P,C),(X,A))
sister_edges = (('U', 'C'), ('U', 'A'), ('V', 'X'), ('V', 'P'), ('U', 'V'))
sister = distribution(sister_edges, ('V', 'X'))  # (X,(P,(C,A)))

assert monophyly == paraphyly
assert tv(monophyly, sister) > 0
print('Site patterns enumerated:', len(monophyly))
print('Maximum pattern-probability difference, monophyly vs paraphyly:', max(abs(monophyly[k] - paraphyly[k]) for k in monophyly))
print('Total variation, monophyly vs paraphyly:', tv(monophyly, paraphyly))
print('Total variation, monophyly vs sister-to-Nephrozoa:', tv(monophyly, sister))
print('Likelihood ratio, monophyly vs paraphyly: exactly 1 for every finite ingroup alignment under the two matched independent-site models.')