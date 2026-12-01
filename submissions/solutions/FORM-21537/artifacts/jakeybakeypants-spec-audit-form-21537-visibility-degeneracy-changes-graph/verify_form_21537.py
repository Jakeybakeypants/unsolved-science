from itertools import combinations


def orientation(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def blocks(a, b, c):
    if orientation(a, b, c) != 0:
        return False
    return sum((x - z) * (y - z) for x, y, z in zip(a, b, c)) < 0


def visibility_edges(points):
    return {
        (i, j)
        for i, j in combinations(range(len(points)), 2)
        if all(
            not blocks(points[i], points[j], p)
            for k, p in enumerate(points)
            if k != i and k != j
        )
    }


def main():
    n = 20
    general = [(i, i * i) for i in range(n)]
    collinear = [(i, 0) for i in range(n)]
    pairs = set(combinations(range(n), 2))
    assert all(orientation(a, b, c) != 0 for a, b, c in combinations(general, 3))
    general_edges = visibility_edges(general)
    collinear_edges = visibility_edges(collinear)
    assert general_edges == pairs
    assert collinear_edges == {(i, i + 1) for i in range(n - 1)}
    missing = len(pairs - collinear_edges)
    assert missing == 171
    assert blocks(collinear[0], collinear[-1], collinear[1])
    print(f'General position: {len(general_edges)}/{len(pairs)} visible pairs')
    print(f'Collinear input: {len(collinear_edges)}/{len(pairs)} visible pairs')
    print(f'Always-complete candidate: {missing} false edges on the collinear input')
    print('Exact unrestricted counterexample: point 1 blocks the pair (0, 19)')


if __name__ == '__main__':
    main()
