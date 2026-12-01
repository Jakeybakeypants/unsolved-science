from fractions import Fraction as Q


def radial_quotient(m):
    # On the unit ball in R^5, use u(r) = r^a (1-r)^2.
    # The common sphere-area factor cancels from both integrals.
    a = -Q(1, 2) + Q(1, m)
    mu = 2 * a + 1
    coeff = (1, -2, 1)
    lap = tuple(c * (a + i) * (a + i + 3) for i, c in enumerate(coeff))

    def integral_square(values):
        return sum(values[i] * values[j] / (mu + i + j)
                   for i in range(3) for j in range(3))

    denominator = integral_square(coeff)
    assert denominator > 0
    return integral_square(lap) / denominator


def main():
    tested = [(radial_quotient(m), m) for m in range(1, 33)]
    minimum, min_m = min(tested)
    # As m grows, only the i=j=0 terms diverge. Their ratio tends
    # to [a(a+3)]^2 at a=-1/2, namely 25/16.
    limiting_quotient = Q(25, 16)
    claimed = (minimum + limiting_quotient) / 2
    assert limiting_quotient < claimed < minimum
    for k in range(6, 25):
        witness_m = 2 ** k
        witness = radial_quotient(witness_m)
        if witness < claimed:
            break
    else:
        raise AssertionError('No counterexample found')
    assert all(value >= claimed for value, _ in tested)
    print(f'Claimed Rellich lower bound: {claimed}')
    print(f'Exact test cases passed: {len(tested)}/{len(tested)}')
    print(f'Minimum tested quotient: {minimum} (m={min_m})')
    print(f'Exact counterexample quotient: {witness} (m={witness_m})')
    print(f'Exact violation margin C - quotient: {claimed - witness} > 0')


if __name__ == '__main__':
    main()
