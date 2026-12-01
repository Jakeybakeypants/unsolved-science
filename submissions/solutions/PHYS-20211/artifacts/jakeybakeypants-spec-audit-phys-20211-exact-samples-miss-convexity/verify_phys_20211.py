from fractions import Fraction as Q


def mul(a, b):
    return (a[0]*b[0], a[0]*b[1] + a[1]*b[0],
            a[0]*b[2] + a[1]*b[1] + a[2]*b[0])


def power(a, n):
    result = (1, 0, 0)
    for _ in range(n):
        result = mul(result, a)
    return result


def divide(a, b):
    c0 = Q(a[0], b[0])
    c1 = (a[1] - b[1]*c0) / b[0]
    c2 = (a[2] - b[1]*c1 - b[2]*c0) / b[0]
    return c0, c1, c2


def jets(x, y, u, v, slopes):
    # Compute exact coefficients through degree two along (x,y) + t*(u,v).
    xx = mul((x, u, 0), (x, u, 0))
    yy = mul((y, v, 0), (y, v, 0))
    r = tuple(a + b for a, b in zip(xx, yy))
    p = (1, 0, 0)
    for k in slopes:
        factor = tuple(a - k*k*b for a, b in zip(xx, yy))
        p = mul(p, power(factor, 4))
    correction = divide(p, power(r, 4*len(slopes) - 1))
    reference = tuple(Q(a, 2) for a in r)
    candidate = tuple(a + b/2 for a, b in zip(reference, correction))
    return reference, candidate


def main():
    slopes = tuple(range(1, 9))
    probes = [(k, s) for k in slopes for s in (-1, 1)]
    directions = [(1, 0), (0, 1), (1, 1)]
    for x, y in probes:
        for u, v in directions:
            reference, candidate = jets(x, y, u, v, slopes)
            assert reference == candidate
    dxx, dyy, dsum = [2*jets(1, 0, u, v, slopes)[1][2]
                      for u, v in directions]
    dxy = (dsum - dxx - dyy) / 2
    determinant = dxx*dyy - dxy*dxy
    assert (dxx, dxy, dyy, determinant) == (2, 0, -846, -1692)
    print(f'{len(probes)} sampled tangent rays: exact energy, gradient, and Hessian agreement with Euclidean energy')
    print('Every sampled Hessian is the identity, with determinant 1')
    print(f'Unsampled ray (1, 0): Hessian [[{dxx}, {dxy}], [{dxy}, {dyy}]], determinant {determinant}')
    print('Positive homogeneous energy passes all sampled checks but fails Finsler strong convexity')


if __name__ == '__main__':
    main()
