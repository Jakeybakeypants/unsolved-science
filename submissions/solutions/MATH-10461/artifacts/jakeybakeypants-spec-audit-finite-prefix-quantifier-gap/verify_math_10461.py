def pepin(n):
    f = (1 << (1 << n)) + 1
    residue = pow(3, (f - 1) // 2, f)
    return f, residue == f - 1


def main():
    # Pepin's theorem: for n >= 1, F_n is prime iff the comparison holds.
    f, prime = pepin(4)
    assert f == 65537 and prime
    print('Positive control: F_4 = 65537 passes Pepin\'s primality test.')
    tested = range(5, 11)
    for n in tested:
        f, prime = pepin(n)
        assert not prime, (n, 'unexpected prime')
        print(f'n={n:2d}  bits={f.bit_length():4d}  exactly certified composite')
    first_unchecked = tested.stop
    print(f'Exact certificates: {len(tested)} of {len(tested)} selected indices.')
    print(f'First unchecked index in this run: n={first_unchecked}, '
          f'F_n has {(1 << first_unchecked) + 1} bits.')
    print(f'Coverage: 5 <= n < {first_unchecked}; the requirement covers all n >= 5.')
    print('No approximation was used. No claim about any unchecked index was verified.')


if __name__ == '__main__':
    main()
