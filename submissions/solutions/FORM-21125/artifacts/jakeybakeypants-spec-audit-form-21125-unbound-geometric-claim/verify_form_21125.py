from itertools import combinations, product


def det(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def in_triangle(p, triangle):
    a, b, c = triangle
    signs = (det(a, b, p), det(b, c, p), det(c, a, p))
    return all(s > 0 for s in signs) or all(s < 0 for s in signs)


def convex_quad(quad):
    return not any(in_triangle(p, quad[:i] + quad[i + 1:]) for i, p in enumerate(quad))


def main():
    grid = tuple(product(range(4), repeat=2))
    eligible = passes_exists = passes_for_all = 0
    witness = None
    for points in combinations(grid, 5):
        if any(det(*triple) == 0 for triple in combinations(points, 3)):
            continue
        eligible += 1
        quads = tuple(combinations(points, 4))
        flags = tuple(convex_quad(q) for q in quads)
        passes_exists += any(flags)
        passes_for_all += all(flags)
        if witness is None and any(flags) and not all(flags):
            good = quads[flags.index(True)]
            bad = quads[flags.index(False)]
            witness = points, good, bad
    assert eligible > 0 and passes_exists == eligible
    assert passes_for_all < eligible and witness is not None
    points, good, bad = witness
    print(f'General-position five-point sets checked exhaustively: {eligible}')
    print(f'EXISTS a convex four-subset: {passes_exists}/{eligible}')
    print(f'FOR ALL four-subsets, convex: {passes_for_all}/{eligible}')
    print(f'Exact disagreement on the same input: {points}')
    print(f'Convex four-subset: {good}')
    print(f'Nonconvex four-subset: {bad}')
    for p in bad:
        triangle = tuple(q for q in bad if q != p)
        if in_triangle(p, triangle):
            a, b, c = triangle
            print(f'Interior point {p}; signed edge determinants: {det(a, b, p)}, {det(b, c, p)}, {det(c, a, p)}')
            break


if __name__ == '__main__':
    main()
