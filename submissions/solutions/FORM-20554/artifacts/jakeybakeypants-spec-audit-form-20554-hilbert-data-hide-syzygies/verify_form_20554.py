from collections import defaultdict
from itertools import combinations_with_replacement


def fibers(exponents, degree):
    groups = defaultdict(list)
    for monomial in combinations_with_replacement(range(len(exponents)), degree):
        weight = sum(exponents[i] for i in monomial)
        groups[weight].append(monomial)
    return groups


def cubic_components(groups):
    total = 0
    for monomials in groups.values():
        supports = [set(m) for m in monomials]
        unseen = set(range(len(monomials)))
        while unseen:
            total += 1
            queue = [unseen.pop()]
            while queue:
                i = queue.pop()
                neighbors = {j for j in unseen if supports[i] & supports[j]}
                unseen.difference_update(neighbors)
                queue.extend(neighbors)
    return total


def audit(exponents):
    linear, quadratic, cubic = (fibers(exponents, n) for n in (1, 2, 3))
    assert {0, 1, 6, 7}.issubset(exponents)
    assert len(linear) == 6
    assert set(quadratic) == set(range(15))
    assert len(cubic) == 22
    # The degree-n image is spanned by one binary monomial per weight.
    # Adding 0 and 7 to a full weight interval gives the next full interval.
    # Hence the common Hilbert function is 1, 6, then 7*n + 1 for n >= 2.
    # Two cubics in a weight fiber differ by a variable times a quadratic
    # relation exactly when they share a variable. The span of edge
    # differences has dimension vertices minus connected components.
    cubic_monomials = sum(map(len, cubic.values()))
    cubic_ideal_dimension = cubic_monomials - len(cubic)
    variable_times_quadrics_rank = cubic_monomials - cubic_components(cubic)
    beta_1_3 = cubic_ideal_dimension - variable_times_quadrics_rank
    print(f'A={exponents}: H=(1, 6, 15, 22, 29, continuing as 7*n + 1)')
    print(f'dim I_2=6; dim I_3={cubic_ideal_dimension}; rank(S_1 I_2)={variable_times_quadrics_rank}; beta_1,3={beta_1_3}')
    return variable_times_quadrics_rank, beta_1_3


a = audit((0, 1, 2, 5, 6, 7))
b = audit((0, 1, 3, 5, 6, 7))
assert a == (28, 6) and b == (32, 2)
print('Exact collision: the full Hilbert functions agree, but the minimal cubic generator counts differ by 4.')
