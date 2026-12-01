from fractions import Fraction


def solve(rates, winds):
    # Normalized steady perpendicular ion momentum balance.
    # Electric acceleration is (1, 0), gyrofrequency is 1,
    # and both prescribed neutral winds point along the x axis.
    total_rate = sum(rates)
    forcing_x = 1 + sum(rate * wind for rate, wind in zip(rates, winds))
    vx = total_rate * forcing_x / (total_rate**2 + 1)
    vy = -forcing_x / (total_rate**2 + 1)
    assert 1 + vy - sum(rate * (vx - wind) for rate, wind in zip(rates, winds)) == 0
    assert -vx - total_rate * vy == 0
    powers = tuple(rate * ((vx - wind)**2 + vy**2) for rate, wind in zip(rates, winds))
    return (vx, vy), powers


rates_a = (Fraction(1), Fraction(3))
rates_b = (Fraction(3), Fraction(1))
common_wind = (Fraction(0), Fraction(0))
distinct_winds = (Fraction(1, 4), Fraction(-1, 4))

drift_a, power_a = solve(rates_a, common_wind)
drift_b, power_b = solve(rates_b, common_wind)
assert drift_a == drift_b == (Fraction(4, 17), Fraction(-1, 17))
assert sum(power_a) == sum(power_b) == Fraction(4, 17)
assert power_a[0] == Fraction(1, 17)
assert power_b[0] == Fraction(3, 17)
print('Common neutral wind: both exact ion drifts =', tuple(map(str, drift_a)))
print('Both total frictional powers per unit ion mass =', sum(power_a))
print('Species 1 frictional power:', power_a[0], 'versus', power_b[0], '| ratio =', power_b[0] / power_a[0])

held_out_a, _ = solve(rates_a, distinct_winds)
held_out_b, _ = solve(rates_b, distinct_winds)
assert held_out_a[0] == Fraction(2, 17)
assert held_out_b[0] == Fraction(6, 17)
print('Distinct neutral winds: ion x drifts =', held_out_a[0], 'versus', held_out_b[0])
print('Absolute difference in ion x drift =', abs(held_out_b[0] - held_out_a[0]))
