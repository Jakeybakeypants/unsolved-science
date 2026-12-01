from fractions import Fraction as Q
from math import factorial


def mul_linear(poly, root):
    out = [Q(0)] * (len(poly) + 1)
    for i, c in enumerate(poly):
        out[i] -= root * c
        out[i + 1] += c
    return out


def derivative_at(poly, x, order):
    return sum((poly[i] * (factorial(i) // factorial(i - order))
                * x ** (i - order) for i in range(order, len(poly))), Q(0))


def partial(poly, x, y, dx, dy):
    if dy > 1:
        return Q(0)
    return derivative_at(poly, x, dx) * (y if dy == 0 else 1)


def curvature(poly, x, y):
    fx = partial(poly, x, y, 1, 0)
    fy = partial(poly, x, y, 0, 1)
    fxx = partial(poly, x, y, 2, 0)
    fxy = partial(poly, x, y, 1, 1)
    fyy = partial(poly, x, y, 0, 2)
    return (fxx * fyy - fxy * fxy) / (1 + fx * fx + fy * fy) ** 2


def main():
    grid = tuple(map(Q, range(-2, 3)))
    order = 3
    q = Q(1, 2)
    p = [Q(1)]
    for a in grid:
        for _ in range(order + 1):
            p = mul_linear(p, a)
    scale = derivative_at(p, q, 0)
    graph = [c / scale for c in mul_linear(p, q)]
    plane = [Q(0)]
    pairs = [(dx, dy) for dx in range(order + 1)
             for dy in range(order + 1 - dx)]
    errors = [abs(partial(graph, x, y, dx, dy) - partial(plane, x, y, dx, dy))
              for x in grid for y in grid for dx, dy in pairs]
    assert len(errors) == 250 and max(errors) == 0
    sample_curvatures = {curvature(graph, x, y) for x in grid for y in grid}
    assert sample_curvatures == {Q(0)}
    k_plane = curvature(plane, q, Q(0))
    k_graph = curvature(graph, q, Q(0))
    assert (k_plane, k_graph) == (0, -1)
    print(f'{len(grid) ** 2} sites, {len(errors)} exact height and derivative comparisons, max difference {max(errors)}')
    print('Both graphs have Gaussian curvature 0 at every checked site')
    print(f'At ({q}, 0), exact Gaussian curvature: plane = {k_plane}, second graph = {k_graph}')


if __name__ == '__main__':
    main()
