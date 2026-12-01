from fractions import Fraction


def magnetic_field(x, y, polarity):
    return 0, polarity * (x + 3), 2


def polarization(x, y, polarity):
    bx, by, bz = magnetic_field(x, y, polarity)
    return bx * bx - by * by, 2 * bx * by, bz


def vertical_current(x, y, polarity):
    left = magnetic_field(x - 1, y, polarity)
    right = magnetic_field(x + 1, y, polarity)
    lower = magnetic_field(x, y - 1, polarity)
    upper = magnetic_field(x, y + 1, polarity)
    return Fraction(right[1] - left[1] - upper[0] + lower[0], 2)


def pressure(x, y, polarity):
    field = magnetic_field(x, y, polarity)
    return 20 - Fraction(sum(component * component for component in field), 2)


def force_balance_residual(x, y, polarity):
    pressure_gradient = Fraction(pressure(x + 1, y, polarity) - pressure(x - 1, y, polarity), 2)
    by = magnetic_field(x, y, polarity)[1]
    lorentz_force_x = -vertical_current(x, y, polarity) * by
    return -pressure_gradient + lorentz_force_x


def main():
    pixels = [(x, y) for x in range(-2, 3) for y in range(-2, 3)]
    reference_polarization = [polarization(x, y, 1) for x, y in pixels]
    reference_current = [vertical_current(x, y, 1) for x, y in pixels]
    for polarity in (1, -1):
        predicted_polarization = [polarization(x, y, polarity) for x, y in pixels]
        predicted_current = [vertical_current(x, y, polarity) for x, y in pixels]
        exact_pass = predicted_polarization == reference_polarization
        flipped_pixels = sum(a == -b for a, b in zip(predicted_current, reference_current))
        current_rmse_squared = Fraction(sum((a - b) ** 2 for a, b in zip(predicted_current, reference_current)), len(pixels))
        max_force_residual = max(abs(force_balance_residual(x, y, polarity)) for x, y in pixels)
        min_pressure = min(pressure(x, y, polarity) for x, y in pixels)
        assert exact_pass and max_force_residual == 0 and min_pressure > 0
        assert set(predicted_current) == {polarity}
        assert flipped_pixels == (0 if polarity == 1 else len(pixels))
        assert current_rmse_squared == (0 if polarity == 1 else 4)
        print(f'Exact polarization match: {exact_pass} on {len(pixels)} pixels | J_z: {polarity:+d} | opposite-sign pixels: {flipped_pixels} | squared current RMSE: {current_rmse_squared} | max force residual: {max_force_residual} | min pressure: {min_pressure}')


if __name__ == '__main__':
    main()
