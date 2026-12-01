from fractions import Fraction


def exact_position(effectiveness, initial_position, time):
    # On x > 0 the relay commands u = -2, so x has constant slope.
    # Once x reaches zero, ideal sliding holds if u = -1 / g is admissible.
    slope = 1 - 2 * effectiveness
    position = initial_position + time * slope
    if position <= 0:
        assert effectiveness > 0
        assert abs(-1 / effectiveness) <= 2
        return Fraction(0)
    return position


def main():
    initial_position = Fraction(1)
    deadline = Fraction(2)
    weakest_certified_gain = Fraction(3, 4)
    degraded_gain = Fraction(1, 4)

    # For every constant g in [3/4, 1], the slope on x > 0 is at
    # most -1/2. This gives an exact uniform bound on reaching time.
    slowest_reaching_rate = 2 * weakest_certified_gain - 1
    reaching_time_bound = initial_position / slowest_reaching_rate
    assert reaching_time_bound == deadline
    assert 1 / weakest_certified_gain <= 2

    for label, gain, expected in (
        ('Nominal', Fraction(1), Fraction(0)),
        ('Certified loss boundary', weakest_certified_gain, Fraction(0)),
        ('Half effectiveness', Fraction(1, 2), Fraction(1)),
        ('Quarter effectiveness', degraded_gain, Fraction(2)),
        ('Total actuator loss', Fraction(0), Fraction(3)),
    ):
        position = exact_position(gain, initial_position, deadline)
        assert position == expected
        print(f'{label}: g={gain}, exact x({deadline})={position}')

    # For every controller obeying |u| <= 2, x_dot >= 1 - 2*g.
    min_degraded_rate = 1 - 2 * degraded_gain
    lower_bound = initial_position + deadline * min_degraded_rate
    assert lower_bound == 2
    print(f'Uniform reaching-time upper bound for g in [3/4, 1]: {reaching_time_bound}')
    print(f'At g=1/4 every controller with |u| <= 2 has x({deadline}) >= {lower_bound}')


if __name__ == '__main__':
    main()
