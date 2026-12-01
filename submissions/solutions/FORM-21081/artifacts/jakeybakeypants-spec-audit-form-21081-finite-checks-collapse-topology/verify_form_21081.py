"""Exact finite checks and a counterexample for an unbounded directed set."""
from itertools import combinations

X = ('x', 0)
S = ('s', 0)
P = ('p', 0)


def leq(a, b):
    if a == b:
        return True
    kind_a, i = a
    kind_b, j = b
    if kind_a == 'd':
        return kind_b == 's' or (kind_b in ('d', 'y') and i <= j)
    return kind_a == 'x' and kind_b == 'y'


def check_truncation(n):
    points = [X, S, P]
    points += [('d', i) for i in range(n)]
    points += [('y', i) for i in range(n)]
    upper = {a: frozenset(b for b in points if leq(a, b)) for a in points}
    directed_count = 0
    checks = 0
    for size in range(1, len(points) + 1):
        for subset in combinations(points, size):
            members = frozenset(subset)
            if not all(upper[a] & upper[b] & members for a, b in combinations(subset, 2)):
                continue
            directed_count += 1
            greatest = [a for a in subset if all(leq(b, a) for b in subset)]
            assert len(greatest) == 1
            for x in points:
                common = upper[x].intersection(*(upper[d] for d in subset))
                assert common == upper[x] & upper[greatest[0]]
                checks += 1
    print(f'{len(points)} points: {directed_count} directed subsets, {checks} exact cone equalities')


def show_infinite_obstruction():
    # The only upper bounds of x are x and the y points. The point d_0
    # excludes x, and d_(j+1) excludes y_j for every nonnegative j.
    assert not leq(('d', 0), X)
    print('Infinite space: common upper bounds of x and all d_i = 0')
    # These sample indices illustrate the rule y_i >= x,d_i and y_i outside {p}.
    for i in (0, 1, 7, 100, 10**12):
        d_i, y_i = ('d', i), ('y', i)
        assert leq(X, y_i) and leq(d_i, y_i) and y_i != P
        assert not leq(('d', i + 1), y_i)
        print(f'i={i}: y_{i} is a common upper bound of x and d_{i} outside {{p}}')
    print('For every i, y_i defeats the required single-index inclusion.')


if __name__ == '__main__':
    for n in range(1, 5):
        check_truncation(n)
    show_infinite_obstruction()
