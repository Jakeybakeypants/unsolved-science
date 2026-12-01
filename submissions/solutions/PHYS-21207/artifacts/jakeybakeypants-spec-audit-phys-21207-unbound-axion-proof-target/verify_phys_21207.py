from fractions import Fraction as Q


def multiply(a, b):
    result = [Q(0)] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            result[i + j] += u * v
    return tuple(result)


def value(poly, x):
    return sum(c * x ** i for i, c in enumerate(poly))


def curvature_at_zero(poly):
    # For V(theta) = P(cos(theta)), V''(0) = -P'(1).
    return -sum(i * c for i, c in enumerate(poly))


def main():
    # Fix theta modulo 2*pi and use the same canonical normalization f_a = 1.
    # V_N(theta) = (1 - cos(N*theta)) / N**2 for N = 1 and N = 4.
    # For x = cos(theta), cos(4*theta) = 8*x**4 - 8*x**2 + 1.
    p1 = (Q(1), Q(-1))
    t4 = (Q(1), Q(0), Q(-8), Q(0), Q(8))
    p4 = tuple((int(i == 0) - c) / 16 for i, c in enumerate(t4))
    assert p1 == (Q(1), Q(-1))
    assert p4 == multiply((Q(0), Q(0), Q(1, 2)), (Q(1), Q(0), Q(-1)))

    # Both factorizations are nonnegative on [-1, 1]. Their complete root
    # sets follow from 1-x and x**2*(1-x**2), respectively.
    roots1 = (1,)
    roots4 = (-1, 0, 1)
    assert all(value(p1, x) == 0 for x in roots1)
    assert all(value(p4, x) == 0 for x in roots4)
    # Cosine has one preimage at each endpoint and two at each interior root
    # per physical field period. Count the vacua without angular sampling.
    n1 = sum(1 if abs(x) == 1 else 2 for x in roots1)
    n4 = sum(1 if abs(x) == 1 else 2 for x in roots4)
    assert (n1, n4) == (1, 4)
    assert value(p1, 1) == value(p4, 1) == 0
    assert curvature_at_zero(p1) == curvature_at_zero(p4) == 1
    assert (value(p1, -1), value(p4, -1)) == (2, 0)

    print('Exact certificates for two compact axion effective potentials:')
    print('Shared field period: 2*pi; shared minimum energy: 0; shared mass squared: 1')
    print(f'Vacua per field period: {n1} versus {n4}')
    print(f'Potential energy at theta = pi: {value(p1, -1)} versus {value(p4, -1)}')
    print('The unique-vacuum claim is exactly true in one model and false in the other.')


if __name__ == '__main__':
    main()
