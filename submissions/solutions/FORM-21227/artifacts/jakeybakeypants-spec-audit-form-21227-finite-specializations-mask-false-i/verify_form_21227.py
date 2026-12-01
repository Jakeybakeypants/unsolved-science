def remainder(a, b):
    while a and a.bit_length() >= b.bit_length():
        a ^= b << (a.bit_length() - b.bit_length())
    return a


def exact_quotient(a, b):
    q = 0
    while a and a.bit_length() >= b.bit_length():
        k = a.bit_length() - b.bit_length()
        q ^= 1 << k
        a ^= b << k
    assert a == 0
    return q


def gcd(a, b):
    while b:
        a, b = b, remainder(a, b)
    return a


def multiply(a, b):
    result = 0
    while b:
        if b & 1:
            result ^= a
        a <<= 1
        b >>= 1
    return result


def irreducible(f):
    degree = f.bit_length() - 1
    return all(remainder(f, g) != 0
               for d in range(1, degree // 2 + 1)
               for g in range(1 << d, 1 << (d + 1)))


def main():
    # Bit i stores the coefficient of T^i over F_2.
    fields = [((1 << (1 << d)) ^ 2) for d in range(1, 9)]
    p = 1
    for f in fields:
        p = multiply(exact_quotient(p, gcd(p, f)), f)

    left, right = p ^ 1, 1
    for f in fields:
        assert remainder(left, f) == remainder(right, f) == 1
    assert left != right
    degree = p.bit_length() - 1
    assert degree == 472

    modulus = next(f for f in range((1 << 9) + 1, 1 << 10, 2) if irreducible(f))
    difference = remainder(left ^ right, modulus)
    assert difference != 0

    print('Exact agreement on all', sum(1 << d for d in range(1, 9)),
          'field-element evaluations across extension degrees 1 through 8.')
    print('Generic identity over F_2(T): false. Difference degree:', degree)
    print('Degree-9 counterexample: irreducible modulus bits =', hex(modulus),
          '; nonzero difference residue bits =', hex(difference))
    print('Minimum degree of a nonzero polynomial passing these checks:', degree)


if __name__ == '__main__':
    main()
