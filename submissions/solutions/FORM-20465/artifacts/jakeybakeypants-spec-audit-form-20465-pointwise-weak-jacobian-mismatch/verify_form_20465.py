from fractions import Fraction as F


def determinant_numerator(x, y, a):
    # For u=(x,y)/sqrt(x*x+y*y+a), the denominator is (x*x+y*y+a)**3.
    return (y*y + a) * (x*x + a) - (x*y)**2


def normalized_disk_mass(a, radius_squared):
    # Integrate a/(t+a)**2 from t=0 to t=radius_squared, with t=r*r.
    # Polar area contributes the factor pi, which is divided out.
    return 1 - a / (radius_squared + a)


def main():
    for x, y in [(F(1, 3), F(1, 4)), (F(-2, 5), F(1, 7)), (F(0), F(1, 2))]:
        for a in [F(0), F(1, 100)]:
            assert determinant_numerator(x, y, a) == a * (x*x + y*y + a)

    # q(t)=(1-4*t)**2 for t<=1/4 and zero after that, t=r*r.
    # The radial test q(r*r) is compactly supported and C^1.
    # For the vortex, u_1 du_2-u_2 du_1=dtheta on the punctured disk.
    # The weak pairing divided by pi is -integral of q'(t) dt.
    q_prime = [F(-8), F(32)]
    b = F(1, 4)
    weak_pairing = -sum(c * b**(k+1) / (k+1) for k, c in enumerate(q_prime))
    assert weak_pairing == 1
    print('Vortex: pointwise determinant is zero a.e.; its integral against q is 0.')
    print(f'Vortex: distributional Jacobian acting on the same test, divided by pi: {weak_pairing}.')
    print('Constant unit map: both pairings are 0.')

    # For a smooth test in [0,1] equal to 1 on r<=1/2 and zero on r>=3/4,
    # the two disk masses bound the test pairing for the smooth regularization.
    for n in (10, 100, 1000):
        a = F(1, n*n)
        lower = normalized_disk_mass(a, F(1, 4))
        upper = normalized_disk_mass(a, F(9, 16))
        assert 0 < lower < upper < 1
        print(f'a={a}: smooth test pairing / pi in [{lower}, {upper}]; both bounds tend to 1.')


if __name__ == '__main__':
    main()
