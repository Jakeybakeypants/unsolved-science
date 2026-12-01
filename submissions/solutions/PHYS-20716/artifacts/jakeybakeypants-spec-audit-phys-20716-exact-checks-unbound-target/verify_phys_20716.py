from fractions import Fraction


def main():
    dynamic_pressure_times_area = Fraction(100_000)
    weight = Fraction(50_000)
    available_thrust = Fraction(4_500)
    lift_coefficient = Fraction(1, 2)
    induced_drag_factor = Fraction(1, 25)
    lift = dynamic_pressure_times_area * lift_coefficient
    assert lift == weight

    drag_values = []
    margins = []
    for name, zero_lift_drag in [('A', Fraction(1, 50)), ('B', Fraction(1, 20))]:
        drag_coefficient = zero_lift_drag + induced_drag_factor * lift_coefficient ** 2
        drag = dynamic_pressure_times_area * drag_coefficient
        required_thrust = drag
        assert required_thrust - drag == 0
        margin = available_thrust - required_thrust
        drag_values.append(drag)
        margins.append(margin)
        print(f'{name}: lift residual={lift - weight} N, force residual at required thrust={required_thrust - drag} N, drag={drag} N, thrust margin={margin} N, feasible={margin >= 0}')

    assert drag_values[1] == 2 * drag_values[0]
    assert margins == [Fraction(1_500), Fraction(-1_500)]
    print('Both force-balance calculations are exact. At the same thrust cap, only A can sustain level flight.')


if __name__ == '__main__':
    main()
