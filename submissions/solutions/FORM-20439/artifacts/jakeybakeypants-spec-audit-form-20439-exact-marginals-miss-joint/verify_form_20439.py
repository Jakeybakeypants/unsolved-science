from collections import Counter
from fractions import Fraction
from itertools import product

BITS = (0, 1)
VIEWS = tuple(product(BITS, repeat=2))


def law(model, secret):
    counts = Counter()
    for r, q in VIEWS:
        view = (r, q) if model == 'independent' else (r, r ^ secret)
        counts[view] += 1
    return {v: Fraction(counts[v], len(VIEWS)) for v in VIEWS}


def project(dist, index):
    return {b: sum(dist[v] for v in VIEWS if v[index] == b) for b in BITS}


def tv(left, right):
    return sum(abs(left[k] - right[k]) for k in left) / Fraction(2)


def pooled(left, right):
    return {v: (left[v] + right[v]) / Fraction(2) for v in VIEWS}


def main():
    pools = []
    for model, expected in [('independent', 0), ('correlated', 1)]:
        left, right = (law(model, s) for s in BITS)
        marginal_tvs = [tv(project(left, i), project(right, i)) for i in BITS]
        full_tv = tv(left, right)
        pools.append(pooled(left, right))
        assert marginal_tvs == [0, 0]
        assert full_tv == expected
        print(f'{model}: coordinate TV = ({marginal_tvs[0]}, {marginal_tvs[1]}); joint TV = {full_tv}')
    pooled_tv = tv(*pools)
    assert pooled_tv == 0
    print(f'Between-model TV after pooling over a uniform secret = {pooled_tv}')
    print('The same exact coordinate certificate is true for both models, but joint noninterference holds for only one.')


if __name__ == '__main__':
    main()
