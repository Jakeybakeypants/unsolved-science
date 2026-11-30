from math import comb


def shifted_power(k, p):
    # In F_p(a)[x]/(x^p-a^p), use x^p=a^p. A key (i,j)
    # denotes x^i*a^j, with 0 <= i < p and a transcendental.
    terms = {}
    for i in range(k + 1):
        q, r = divmod(i, p)
        key = (r, k - i + p*q)
        terms[key] = (terms.get(key, 0) + comb(k, i)*(-1)**(k-i)) % p
    return {key: c for key, c in terms.items() if c}


def main():
    p = 3
    # Coefficients of x^3-t, in ascending x degree. Each tuple
    # gives coefficients in ascending t degree over F_3.
    f = ((0, 2), (0,), (0,), (1,))
    assert f[-1] == (1,)
    assert all(c[0] == 0 for c in f[:-1])
    assert f[0][1] != 0
    print('Eisenstein at t: constant coefficient has t-adic valuation 1; quotient over F_3(t) is a degree-3 field.')
    print('The quotient is regular: Krull dimension 0 and maximal ideal needs 0 generators.')
    powers = [shifted_power(k, p) for k in range(1, p + 1)]
    assert powers == [{(0,1): 2, (1,0): 1}, {(0,2): 1, (1,1): 1, (2,0): 1}, {}]
    print('After the degree-3 extension t=a^3, nonzero basis-term counts for (x-a)^1, (x-a)^2, (x-a)^3:', [len(v) for v in powers])
    print('Exact nilpotency index: 3. The regular source is not geometrically reduced and hence not smooth over F_3(t).')
    print('Its function field has the same nonreduced base change, so no smooth integral birational model exists over F_3(t).')


if __name__ == '__main__':
    main()
