from fractions import Fraction


def horner(coefficients, z):
    value = 0
    for coefficient in reversed(coefficients):
        value = value * z + coefficient
    return value


def main():
    # Standard Dirichlet coordinates: z = 2**(-s), w = 3**(-t).
    # F = w and G = w + w**2 * H(z) * exp(z) are entire Dirichlet series.
    # H = z**k times the product of (z - r) over the probe radii r.
    k = 12
    roots = (1, 2, 4, 8)
    h = [0] * k + [1]
    for r in roots:
        product = [0] * (len(h) + 1)
        for j, coefficient in enumerate(h):
            product[j] -= r * coefficient
            product[j + 1] += coefficient
        h = product

    # The convolution with exp(z) cannot affect any coefficient below k.
    assert h[:k] == [0] * k and h[k] != 0
    print(f'Exact coefficient agreement: every second index for first index below {2**k}')
    print(f'First differing coefficient: a[{2**k}, 9] = 0 versus {h[k]}')
    for j, r in enumerate(roots):
        assert horner(h, r) == 0
        for t in (0, -1, -2):
            w = 3**(-t)
            print(f'Exact point agreement at (s,t)=({-j},{t}): F = G = {w}')

    # M is the supremum over imaginary shifts at fixed real parts.
    # mu is the largest absolute Dirichlet term there.
    # For z >= 128, A = sum(abs(h[j]) * z**j) >= z.
    # H/A is a product of increasing factors (z-r)/(z+r), so its
    # value at 128 is a lower bound on the whole ray.
    z0 = 128
    absolute_h = [abs(coefficient) for coefficient in h]
    assert absolute_h[-1] == 1 and len(h) > 1
    factor = Fraction(horner(h, z0), horner(absolute_h, z0))
    assert factor > Fraction(1, 2)
    print(f'H/A >= {factor} > 1/2 for all real z >= {z0}')

    # For real z >= 128 the largest z**n/n! occurs at m = floor(z).
    # Stirling's lower bound gives z**m/m! <= exp(z)/sqrt(2*pi*m):
    # use m*log(z/m) <= z-m. Since m >= z/2, this is <= exp(z)/sqrt(z).
    # The coefficient convolution then bounds mu_G by
    # w + w**2*A*exp(z)/sqrt(z) <= 2*w**2*A*exp(z)/sqrt(z) for w >= 1.
    # Evaluating at zero imaginary shifts gives M_G >= w**2*H*exp(z).
    # Thus M_G/mu_G > sqrt(z)/4 throughout the ray for every w >= 1.
    # M_F/mu_F = 1 everywhere because F has only one term.
    for p in (8, 12, 20, 40):
        lower = Fraction(2**(p // 2), 4)
        assert lower > 2
        print(f'For all real s <= {-p} and t <= 0: M_F/mu_F = 1, M_G/mu_G > {lower}')
    print('Exceptional set M/mu > 2 in the strip -1 <= t <= 0:')
    print('F: area 0. G: infinite area, since it contains the entire strip tail s <= -8.')


if __name__ == '__main__':
    main()
