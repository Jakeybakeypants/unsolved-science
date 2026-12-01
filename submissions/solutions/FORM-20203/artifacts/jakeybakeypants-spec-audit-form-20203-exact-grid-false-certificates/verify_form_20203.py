from fractions import Fraction as Q
from itertools import product
from math import prod


def jets(t, nodes):
    # p(t) is the first derivative of the last map component.
    # Hermite interpolation sets p(a) = 0 and p'(a) = 1/4 at each node a.
    p = Q(0)
    q = Q(0)
    for a in nodes:
        others = tuple(b for b in nodes if b != a)
        factors = tuple((t - b) / (a - b) for b in others)
        lagrange = prod(factors)
        derivative = sum(prod(factors[j] for j in range(len(factors)) if j != i) / (a - b)
                         for i, b in enumerate(others))
        p += (t - a) * lagrange**2 / 4
        q += (lagrange**2 + 2 * (t - a) * lagrange * derivative) / 4
    return p, q


def residual(point, nodes):
    # u(x) = (x1, x2, x3, x4, f(x1)), with f' = p and f'' = q.
    # For n = 4 and H = 1, the flux is (4 + p^2) times the gradient.
    # The oriented cross product of the four derivative vectors is (-p,0,0,0,1).
    p, q = jets(point[0], nodes)
    return (2 * p * q + p, Q(0), Q(0), Q(0), (4 + 3 * p**2) * q - 1)


def main():
    nodes = tuple(Q(k, 4) for k in range(-2, 3))
    grid_max = max(abs(v) for point in product(nodes, repeat=4)
                   for v in residual(point, nodes))
    witness = (Q(3, 4), Q(0), Q(0), Q(0))
    off_grid = residual(witness, nodes)
    assert grid_max == 0
    assert off_grid[-1] > 0
    print(f'Exact sampled residual: {grid_max} at all {len(nodes)**4} grid points')
    print('The gradient has rank four everywhere: its top block is the identity.')
    print(f'Interior witness {witness}: exact fifth residual component = {off_grid[-1]}')
    print('The residual is continuous and nonzero on an open neighborhood, so the map is not a weak solution.')
    print('This tests finite exact collocation, not a deployed verifier.')


if __name__ == '__main__':
    main()
