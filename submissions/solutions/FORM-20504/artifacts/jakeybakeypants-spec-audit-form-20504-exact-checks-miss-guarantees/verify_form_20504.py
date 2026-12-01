from fractions import Fraction
from itertools import combinations


def minimum_vertex_cover(order, edges):
    for size in range(order + 1):
        for vertices in combinations(range(order), size):
            cover = set(vertices)
            if all(u in cover or v in cover for u, v in edges):
                return cover


def candidate(order, edges):
    if order <= 5:
        return minimum_vertex_cover(order, edges)
    return set(range(order))


def verify_instance(cover, edges, optimum):
    return all(u in cover or v in cover for u, v in edges) and len(cover) <= 2 * optimum


def main():
    checked = 0
    for order in range(1, 6):
        possible_edges = tuple(combinations(range(order), 2))
        for mask in range(1 << len(possible_edges)):
            edges = tuple(edge for index, edge in enumerate(possible_edges) if mask & (1 << index))
            optimum = len(minimum_vertex_cover(order, edges))
            cover = candidate(order, edges)
            assert len(cover) == optimum
            assert verify_instance(cover, edges, optimum)
            checked += 1
    assert checked == 1099
    print(f'Exact exhaustive check: {checked} of {checked} labeled graphs passed with zero optimality gap.')

    for order in (6, 32, 128):
        edges = tuple((0, leaf) for leaf in range(1, order))
        optimum = len(minimum_vertex_cover(order, edges))
        cover = candidate(order, edges)
        assert optimum == 1
        assert all(u in cover or v in cover for u, v in edges)
        assert not verify_instance(cover, edges, optimum)
        ratio = Fraction(len(cover), optimum)
        assert ratio == order
        print(f'Star on {order} vertices: candidate cost {len(cover)}, exact optimum {optimum}, ratio {ratio}, claimed bound 2.')


if __name__ == '__main__':
    main()