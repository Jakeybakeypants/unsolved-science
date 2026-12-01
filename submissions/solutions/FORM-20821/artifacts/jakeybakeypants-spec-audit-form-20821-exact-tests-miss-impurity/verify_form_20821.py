from math import gcd, lcm


def kernel_size(multiplier, modulus):
    return sum(multiplier * x % modulus == 0 for x in range(modulus))


def main():
    limit = 100
    multiplier = 101
    tested = range(2, limit + 1)
    for modulus in tested:
        pure = kernel_size(1, modulus)
        impure = kernel_size(multiplier, modulus)
        assert pure == impure == 1
        assert impure == gcd(multiplier, modulus)
    first_failure = next(m for m in range(2, multiplier + 1) if kernel_size(multiplier, m) > 1)
    assert first_failure == multiplier
    pure = kernel_size(1, first_failure)
    impure = kernel_size(multiplier, first_failure)
    assert (pure, impure) == (1, 101)
    assert multiplier % first_failure == 0 and 1 % first_failure != 0
    bypass = lcm(*tested) + 1
    assert all(gcd(bypass, m) == 1 for m in tested)
    assert gcd(bypass, bypass) == bypass > 1
    print(f'Exact injectivity tests passed by both embeddings: {len(tested)}/{len(tested)}')
    print(f'First distinguishing modulus: {first_failure}')
    print(f'Kernel sizes at that modulus: split embedding={pure}, non-pure embedding={impure}')
    print('Non-purity witness: 1 is nonzero modulo 101 but maps to (0, 0).')
    print('General construction: 1 + lcm(test moduli) passes every listed test and fails at its own modulus.')


if __name__ == '__main__':
    main()
