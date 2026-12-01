from fractions import Fraction


def main():
    steps = 64
    cutoff = Fraction(1, 2 ** (steps - 1))
    zero = Fraction(0)

    def s(x):
        return x / 2

    def t_reference(x):
        return x / 4

    def t_altered(x):
        return x / 4 + max(cutoff - x, zero) / 8

    def trace(t, count):
        x = Fraction(1)
        records = []
        for _ in range(count):
            value = t(x)
            next_x = 2 * value
            assert s(next_x) == value
            records.append((x, s(x), value, next_x))
            x = next_x
        return records

    # The altered map is continuous at the cutoff and affine on each side.
    # Its left and right slopes are 1/8 and 1/4. The reference slope is 1/4.
    left_slope = (t_altered(cutoff) - t_altered(zero)) / cutoff
    right_slope = (t_altered(2 * cutoff) - t_altered(cutoff)) / cutoff
    assert left_slope == Fraction(1, 8)
    assert right_slope == Fraction(1, 4)
    assert t_altered(cutoff) == t_reference(cutoff)
    lipschitz_bound = 2 * max(left_slope, right_slope)
    assert lipschitz_bound == Fraction(1, 2)

    reference = trace(t_reference, steps)
    altered = trace(t_altered, steps)
    assert reference == altered
    assert reference[-1][-1] == cutoff / 2
    next_reference = trace(t_reference, steps + 1)[-1][-1]
    next_altered = trace(t_altered, steps + 1)[-1][-1]
    assert next_altered - next_reference == cutoff / 8

    # Both iteration maps x -> 2*T(x) are contractions on the complete real line.
    # Their unique fixed points are the respective Jungck orbit limits.
    reference_limit = zero
    altered_limit = cutoff / 3
    assert s(reference_limit) == t_reference(reference_limit)
    assert s(altered_limit) == t_altered(altered_limit)
    assert altered_limit > reference_limit
    # S fixes only zero, so T(0) decides common fixed-point existence here.
    assert s(zero) == t_reference(zero) == zero
    assert t_altered(zero) == cutoff / 8 > zero

    print(f'Exactly identical Jungck transitions: {steps}')
    print(f'Global Lipschitz bound for both iteration maps: {lipschitz_bound}')
    print(f'Iterate gap at step {steps + 1}: {next_altered - next_reference}')
    print(f'Exact orbit limits: {reference_limit} versus {altered_limit}')
    print(f'Common fixed-point residual at the only fixed point of S: 0 versus {t_altered(zero)}')


if __name__ == '__main__':
    main()
