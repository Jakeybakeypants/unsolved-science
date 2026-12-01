from itertools import combinations, product


def path_vertices(n):
    return {v for v in product((0, 1), repeat=n) if not any(a and b for a, b in zip(v, v[1:]))}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return (y * w - z * v, z * u - x * w, x * v - y * u)


def facets_3d(vertices):
    faces = set()
    for a, b, c in combinations(vertices, 3):
        normal = cross(sub(b, a), sub(c, a))
        if not any(normal):
            continue
        side = {v: dot(normal, sub(v, a)) for v in vertices}
        if min(side.values()) >= 0 or max(side.values()) <= 0:
            faces.add(frozenset(v for v, s in side.items() if s == 0))
    return faces


def main():
    counts = [1, 2]
    for n in range(2, 13):
        counts.append(counts[-1] + counts[-2])
    for n in range(3, 13):
        p = path_vertices(n)
        tail = (0,) * (n - 3)
        removed = (1, 0, 1) + tail
        inserted = (1, 1, 1) + tail
        assert removed in p and inserted not in p
        q = (p - {removed}) | {inserted}
        # Both hulls are full dimensional because they contain zero and the unit vectors.
        basis = {(0,) * n} | {tuple(int(i == j) for j in range(n)) for i in range(n)}
        assert basis <= p and basis <= q
        # Every binary point is exposed by the linear functional with signs given by its bits.
        assert len(p) == len(q) == counts[n]
        print(f'n={n}: exact vertex count P={len(p)}, Q={len(q)}, F_(n+2)={counts[n]}')
        if n == 3:
            pf = sorted(map(len, facets_3d(p)))
            qf = sorted(map(len, facets_3d(q)))
            assert pf == [3, 3, 3, 3, 4]
            assert qf == [3, 3, 3, 3, 3, 3]
            print(f'n=3: P has {len(pf)} facets with sizes {pf}; Q has {len(qf)} facets with sizes {qf}')
    print('Exact vertex counts agree, but exact facet counts disagree. No floating-point arithmetic used.')


if __name__ == '__main__':
    main()
