from itertools import combinations

DIM = 7
BASIS = [tuple(int(i == j) for i in range(DIM)) for j in range(DIM)]
TRIPLES = [(1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 4, 7),
           (1, 7, 6), (2, 5, 7), (3, 6, 5)]
PRODUCTS = []
for a, b, c in TRIPLES:
    for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
        PRODUCTS.append((i - 1, j - 1, k - 1))


def add(a, b):
    return tuple(i + j for i, j in zip(a, b))


def sub(a, b):
    return tuple(i - j for i, j in zip(a, b))


def scale(k, a):
    return tuple(k * i for i in a)


def dot(a, b):
    return sum(i * j for i, j in zip(a, b))


def cross(a, b):
    result = [0] * DIM
    for i, j, k in PRODUCTS:
        result[k] += a[i] * b[j] - a[j] * b[i]
    return tuple(result)


def covariant_derivative_j(x, direction, argument):
    # The round sphere connection projects the ambient derivative onto T_x S^6.
    derivative = cross(direction, argument)
    return sub(derivative, scale(dot(x, derivative), x))


def main():
    # Compare coefficients of x cross (x cross w) = x*(x dot w) - w*(x dot x).
    # Both sides are quadratic in x and linear in w.
    checks = 0
    for w in BASIS:
        for a in BASIS:
            assert cross(a, cross(a, w)) == sub(scale(dot(a, w), a), w)
            checks += DIM
        for a, b in combinations(BASIS, 2):
            actual = add(cross(a, cross(b, w)), cross(b, cross(a, w)))
            expected = add(scale(dot(a, w), b), scale(dot(b, w), a))
            assert actual == expected
            checks += DIM

    # The alternating cross product gives a polynomial tangent endomorphism.
    x, u, v = BASIS[0], BASIS[1], BASIS[3]
    assert dot(x, x) == 1 and dot(x, u) == 0 and dot(x, v) == 0
    ju, jv = cross(x, u), cross(x, v)
    first = sub(covariant_derivative_j(x, ju, v),
                covariant_derivative_j(x, jv, u))
    second = sub(covariant_derivative_j(x, v, u),
                 covariant_derivative_j(x, u, v))
    n_uv = add(first, cross(x, second))
    assert n_uv == scale(4, BASIS[6])
    assert dot(x, n_uv) == 0 and dot(n_uv, n_uv) == 16
    print(f'Exact scalar coefficient equalities verified: {checks}')
    print('J_x squared equals -Id on every tangent space of S^6.')
    print(f'N_J(e2, e4) at e1 = {n_uv}. Squared norm = {dot(n_uv, n_uv)}.')
    print('The exact global almost-complex certificate fails integrability.')


if __name__ == '__main__':
    main()
