from math import isqrt


def mass_squared(charge, cutoff, truncated):
    x, y = charge
    norm_squared = x * x + y * y
    on_even_sublattice = x % 2 == 0 and y % 2 == 0
    superextremal = on_even_sublattice and (
        not truncated or norm_squared <= cutoff * cutoff
    )
    return norm_squared if superextremal else 9 * norm_squared


def main():
    cutoff = 100
    checked = 0
    witnesses = 0
    for x in range(-cutoff, cutoff + 1):
        height = isqrt(cutoff * cutoff - x * x)
        for y in range(-height, height + 1):
            norm_squared = x * x + y * y
            if norm_squared == 0:
                continue
            charge = (x, y)
            full = mass_squared(charge, cutoff, truncated=False)
            truncated = mass_squared(charge, cutoff, truncated=True)
            assert full == truncated
            checked += 1
            if x % 2 == 0 and y % 2 == 0:
                assert 4 * truncated <= 9 * norm_squared
                witnesses += 1

    print(f'Identical exact masses at {checked} nonzero charges within radius {cutoff}')
    print(f'Both spectra pass all {witnesses} in-radius tests of the index-4 sublattice')
    # For any integer basis B of determinant magnitude D, B adj(B) = det(B) I.
    # Thus D times each coordinate vector belongs to the sublattice.
    # The construction below supplies a failing vector for every positive D.
    for index in (1, 4, 100, 101, 1000000):
        x = 2 * index * (cutoff // (2 * index) + 1)
        charge = (x, 0)
        assert x % index == 0 and x > cutoff
        bound = 9 * x * x
        full = 4 * mass_squared(charge, cutoff, truncated=False)
        truncated = 4 * mass_squared(charge, cutoff, truncated=True)
        assert full < bound < truncated
        print(f'Index {index}: charge {charge}, exact ratios to extremal mass squared 4/9 and 4/1')


if __name__ == '__main__':
    main()
