BASIS = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def bracket(a, b):
    x, y, z = a
    p, q, r = b
    return (2 * (y * r - z * q), 2 * (z * p - x * r), 2 * (x * q - y * p))


def inertia(u):
    x, y, z = u
    return (x, y, 2 * z)


def residuals(a, u):
    return tuple(sum(c * d for c, d in zip(bracket(a, e), inertia(u))) for e in BASIS)


def main():
    witness = (1, 0, 1)
    right = (0, 0, 1)
    enlarged_left = inertia(witness)
    assert tuple(a - b for a, b in zip(enlarged_left, right)) == witness
    assert residuals(witness, witness) == (0, 2, 0)
    assert residuals(enlarged_left, witness) == (0, 0, 0)
    print('Same Berger metric and velocity:', witness)
    print('Left SU(2) residuals:', residuals(witness, witness))
    print('SU(2) x U(1) residuals:', residuals(enlarged_left, witness))

    total = left_count = enlarged_count = 0
    for x in range(-2, 3):
        for y in range(-2, 3):
            for z in range(-2, 3):
                u = (x, y, z)
                if u == (0, 0, 0):
                    continue
                a = inertia(u)
                b = (0, 0, z)
                assert tuple(c - d for c, d in zip(a, b)) == u
                left = residuals(u, u)
                enlarged = residuals(a, u)
                assert left == (-2 * y * z, 2 * x * z, 0)
                assert enlarged == (0, 0, 0)
                total += 1
                left_count += left == (0, 0, 0)
                enlarged_count += enlarged == (0, 0, 0)
    assert (total, left_count, enlarged_count) == (124, 28, 124)
    print(f'Velocities passing the geodesic lemma: left SU(2) {left_count}/{total}, enlarged group {enlarged_count}/{total}')
    print('For every real u, the enlarged generator has left part Iu and right part Iu minus u on the third axis.')
    print('Its residual vanishes identically because the cross product of Iu with any test vector is orthogonal to Iu.')


if __name__ == '__main__':
    main()
