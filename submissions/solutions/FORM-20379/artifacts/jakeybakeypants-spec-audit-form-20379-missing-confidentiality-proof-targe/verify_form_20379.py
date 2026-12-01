from fractions import Fraction


def public_marginal(joint):
    return tuple(sum(row[y] for row in joint) for y in range(2))


def conditional_tv(joint):
    first, second = joint
    return sum(
        abs(first[y] / sum(first) - second[y] / sum(second))
        for y in range(2)
    ) / 2


def main():
    quarter = Fraction(1, 4)
    half = Fraction(1, 2)
    zero = Fraction(0)
    # Rows index the secret bit. Columns index the public bit.
    independent = ((quarter, quarter), (quarter, quarter))
    copied = ((half, zero), (zero, half))

    for joint in (independent, copied):
        assert all(p >= 0 for row in joint for p in row)
        assert tuple(map(sum, joint)) == (half, half)
        assert public_marginal(joint) == (half, half)

    independent_tv = conditional_tv(independent)
    copied_tv = conditional_tv(copied)
    assert independent_tv == 0
    assert copied_tv == 1
    print('Both models have total mass 1, a uniform secret, and a uniform public output.')
    print(f'Conditional total variation, independent output: {independent_tv}')
    print(f'Conditional total variation, copied secret: {copied_tv}')
    print('Exact marginal verification leaves perfect independence and full disclosure indistinguishable.')


if __name__ == '__main__':
    main()
