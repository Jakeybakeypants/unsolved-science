from fractions import Fraction


def multiply_by_linear(coeffs, root):
    out = [0] * (len(coeffs) + 1)
    for i, coeff in enumerate(coeffs):
        out[i] -= root * coeff
        out[i + 1] += coeff
    return out


def at(coeffs, x):
    value = 0
    for coeff in reversed(coeffs):
        value = value * x + coeff
    return value


def certificate(coeffs, n, amplitude):
    # y = 2*n*x; interior test nodes x = i/n have y = 2*i.
    second = [i * (i - 1) * coeffs[i] for i in range(2, len(coeffs))]
    return (amplitude * at(coeffs, 0), amplitude * at(coeffs, 2 * n)) + tuple(
        amplitude * (2 * n) ** 2 * at(second, 2 * i) for i in range(1, n)
    )


print('Specification witness: u_xx = 0 on (0, 1), u(0) = u(1) = 0')
print('The unique classical solution is zero: u_xx = 0 implies u is affine.')
for n in (4, 8, 16, 32):
    coeffs = [1]
    for i in range(n + 1):
        for _ in range(3):
            coeffs = multiply_by_linear(coeffs, 2 * i)
    amplitude = Fraction(1_000_000, at(coeffs, 1))
    reference = certificate([0], n, 1)
    observed = certificate(coeffs, n, amplitude)
    error = abs(amplitude * at(coeffs, 1))
    assert observed == reference == (0,) * (n + 1)
    assert error == 1_000_000
    print(f'{n - 1} interior nodes: identical exact certificates; error at x=1/{2 * n} is {error}; degree={len(coeffs) - 1}')
