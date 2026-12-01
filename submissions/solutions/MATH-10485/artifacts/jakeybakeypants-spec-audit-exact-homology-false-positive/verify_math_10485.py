from collections import deque


def compose(p, q):
    return tuple(p[i] for i in q)


def inverse(p):
    return tuple(p.index(i) for i in range(len(p)))


def order(p):
    identity = tuple(range(len(p)))
    result = p
    n = 1
    while result != identity:
        result = compose(result, p)
        n += 1
    return n


def det3(matrix):
    (a, b, c), (d, e, f), (g, h, i) = matrix
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def main():
    # One vertex, three loop edges, and three 2-cells.
    # Uppercase letters in the relators denote inverses.
    relators = ('xxZYX', 'yyyZYX', 'zzzzzZYX')
    boundary = [[r.count(g) - r.count(g.upper()) for r in relators] for g in 'xyz']
    determinant = det3(boundary)
    assert determinant == -1
    print(f'Ordinary integral cellular d2 = {boundary}, determinant = {determinant}')
    print('Exact ordinary homology: H_0 = Z, H_1 = H_2 = 0.')

    identity = tuple(range(5))
    x = (1, 0, 3, 2, 4)
    y = (2, 1, 4, 3, 0)
    z = inverse(compose(x, y))
    images = dict(zip('xyz', (x, y, z)))
    images.update({g.upper(): inverse(images[g]) for g in 'xyz'})
    for relator in relators:
        value = identity
        for g in relator:
            value = compose(value, images[g])
        assert value == identity
    orders = tuple(order(p) for p in (x, y, z))
    assert orders == (2, 3, 5)
    seen = {identity}
    pending = deque([identity])
    while pending:
        p = pending.popleft()
        for g in (x, y):
            q = compose(p, g)
            if q not in seen:
                seen.add(q)
                pending.append(q)
    degree = len(seen)
    assert degree == 60
    lifted_cells = tuple(degree * n for n in (1, 3, 3))
    chi = lifted_cells[0] - lifted_cells[1] + lifted_cells[2]
    lower_bound = chi - 1
    print(f'Quotient generator orders = {orders}; quotient size = {degree}.')
    print(f'Connected cover cell counts = {lifted_cells}; chi = {chi}; rational b_2 >= {lower_bound}.')
    print('The central cyclic kernel is finite by transfer from the perfect group to its index-60 kernel.')
    print(f'Thus the cover has rational b_2 = {lower_bound}, and the simply connected universal cover has b_2 >= {lower_bound}.')
    print('Ordinary acyclicity therefore gives a false positive for asphericity.')


if __name__ == '__main__':
    main()
