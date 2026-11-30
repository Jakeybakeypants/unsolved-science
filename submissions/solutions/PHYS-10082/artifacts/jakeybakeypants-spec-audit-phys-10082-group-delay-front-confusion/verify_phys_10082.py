from fractions import Fraction


def main():
    # Units are chosen so the vacuum transit time L/c is 1.
    vacuum_delay = Fraction(1)
    a = Fraction(1000)
    b = Fraction(1001)

    # H(s) = exp(-s*T)*(s+a)/(s+b).
    # The partial fractions give a unit impulse and an exponential tail,
    # both delayed by T. The impulse determines the step response jump.
    assert 0 < a < b
    impulse_weight = (a - b) * 0 + 1
    front_delay = vacuum_delay
    step_before_front = Fraction(0)
    step_at_front = impulse_weight

    # The negative logarithmic derivative at s=0 gives the group delay.
    group_delay = vacuum_delay - 1 / a + 1 / b
    group_speed_over_c = vacuum_delay / group_delay
    front_speed_over_c = vacuum_delay / front_delay

    assert 0 < group_delay < vacuum_delay
    assert group_speed_over_c == Fraction(1001000, 1000999)
    assert step_before_front == 0 and step_at_front == 1
    assert front_speed_over_c == 1

    print(f'Vacuum transit time: {vacuum_delay}')
    print(f'Low-frequency group and limiting phase delay: {group_delay}')
    print(f'Apparent advance relative to vacuum: {vacuum_delay - group_delay}')
    print(f'Inferred group speed / c: {group_speed_over_c} > 1')
    print(f'Step response before front: {step_before_front}, at front: {step_at_front}')
    print(f'Front speed / c: {front_speed_over_c}')


if __name__ == '__main__':
    main()
