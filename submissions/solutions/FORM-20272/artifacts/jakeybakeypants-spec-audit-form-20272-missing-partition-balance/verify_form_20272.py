from itertools import combinations


def minimum_cut(vertices, edges, sizes):
    best = None
    for size in sizes:
        for side in combinations(vertices, size):
            members = set(side)
            cut = sum((u in members) != (v in members) for u, v in edges)
            candidate = (cut, side)
            if best is None or candidate < best:
                best = candidate
    return best


def main():
    vertices = tuple(range(10))
    edges = (
        tuple(combinations(range(3), 2))
        + tuple(combinations(range(3, 10), 2))
        + ((2, 3),)
    )
    unrestricted_cut, unrestricted_side = minimum_cut(vertices, edges, range(1, 10))
    bisection_cut, bisection_side = minimum_cut(vertices, edges, (5,))
    assert (unrestricted_cut, unrestricted_side) == (1, (0, 1, 2))
    assert (bisection_cut, bisection_side) == (10, (0, 1, 2, 3, 4))
    print(f'Nonempty bipartition optimum: {unrestricted_cut} crossing edge, side {unrestricted_side}, sizes 3 and 7')
    print(f'Minimum bisection optimum: {bisection_cut} crossing edges, side {bisection_side}, sizes 5 and 5')
    print(f'Exact objective gap: {bisection_cut - unrestricted_cut} crossing edges')


if __name__ == '__main__':
    main()
