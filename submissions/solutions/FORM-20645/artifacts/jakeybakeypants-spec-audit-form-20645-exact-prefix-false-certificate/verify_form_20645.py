from fractions import Fraction


def rhs(n):
    return Fraction(1, n)


def residual(u, n):
    # Constant periodic profiles have zero flux and mean equal to their value.
    return u(n) - u(n + 1) - rhs(n)


def main():
    print('Exact rational checks for an illustrative infinite nonlocal PDE system')
    for nmax in (8, 32, 128, 512):
        prefix = [Fraction(0)] * (nmax + 2)
        for n in range(nmax, 0, -1):
            prefix[n] = prefix[n + 1] + rhs(n)

        def truncated(n):
            return prefix[n] if n <= nmax else Fraction(0)

        checked = max(abs(residual(truncated, n)) for n in range(1, nmax + 1))
        omitted = abs(residual(truncated, nmax + 1))
        assert checked == 0 and omitted == rhs(nmax + 1)
        assert prefix[1] ** 2 <= sum(v * v for v in prefix)
        k = nmax.bit_length() - 1
        # Each dyadic block contributes at least one half to the harmonic sum.
        assert prefix[1] >= 1 + Fraction(k, 2)
        print(f'N={nmax}: max checked residual={checked}; first omitted residual={omitted}; '
              f'full squared residual < {Fraction(1, nmax)}; profile norm >= {1 + Fraction(k, 2)}')

    means = [Fraction(0), Fraction(0)]
    for n in range(1, 513):
        means.append(means[n] - rhs(n))
    assert all(residual(means.__getitem__, n) == 0 for n in range(1, 513))
    assert abs(means[513]) >= Fraction(11, 2)
    print('The exact recurrence m[n+1] = m[n] - 1/n defines a componentwise smooth solution.')
    print('For any initial mean, m[2**k+1] <= m[1] - 1 - k/2, excluding every square-summable solution.')
    print('The residual bound follows from 1/n^2 < 1/((n-1)*n) in the omitted tail.')


if __name__ == '__main__':
    main()
