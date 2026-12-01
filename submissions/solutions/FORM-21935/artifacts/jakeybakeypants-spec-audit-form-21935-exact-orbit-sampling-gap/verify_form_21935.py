from fractions import Fraction


def main():
    beta = Fraction(1, 2)
    steps = 32
    starts = tuple(Fraction(k, 7) for k in range(-128, 129))
    bound = max(map(abs, starts)) + 1

    def contraction(x):
        return beta * x

    def convex_map(x):
        return max(contraction(x), 2 * x - 2 * bound)

    checks = 0
    for start in starts:
        x = start
        for _ in range(steps):
            y = convex_map(x)
            z = convex_map(y)
            assert y == contraction(x) and z == contraction(contraction(x))
            assert abs(z - y) == beta * abs(y - x)
            checks += 1
            x = y

    witness = 2 * bound + 1
    y = convex_map(witness)
    z = convex_map(y)
    ratio = abs(z - y) / abs(y - witness)
    assert ratio == 2 and ratio > beta
    assert convex_map(0) == 0 and convex_map(2 * bound) == 2 * bound
    print(f'Exact orbital checks passed: {checks}; all sampled orbit values agree')
    print(f'At x = {witness}, consecutive orbit-step ratio = {ratio}; required bound = {beta}')
    print(f'Convex map has distinct fixed points 0 and {2 * bound}; x/2 has only 0')


if __name__ == '__main__':
    main()
