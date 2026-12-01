from fractions import Fraction


def baseline(days):
    return 12 * days


def total(fixed_mass, daily_mass, days):
    return fixed_mass + daily_mass * days


calibration_day = 10
mission_day = 6
models = [(20, 8), (60, 4)]
calibration_totals = [total(f, r, calibration_day) for f, r in models]
assert calibration_totals == [100, 100]
assert all(r < 12 for f, r in models)
assert all(m < baseline(calibration_day) for m in calibration_totals)

# The difference in parameters is invisible at the calibration duration.
delta_fixed = models[1][0] - models[0][0]
delta_daily = models[1][1] - models[0][1]
assert delta_fixed + calibration_day * delta_daily == 0
assert delta_fixed + mission_day * delta_daily == 16

mission_totals = [total(f, r, mission_day) for f, r in models]
savings = [baseline(mission_day) - m for m in mission_totals]
break_even = [Fraction(f, 12 - r) for f, r in models]
assert mission_totals == [68, 84]
assert savings == [4, -12]
assert break_even[0] < mission_day < break_even[1]

print('Illustrative mass ledger; no claims about measured hardware.')
print(f'Day {calibration_day}: both totals are 100 kg versus {baseline(calibration_day)} kg for the baseline.')
print('Both recurring rates are below the baseline: 8 and 4 versus 12 kg/day.')
print(f'Day {mission_day}: totals are {mission_totals} kg versus {baseline(mission_day)} kg for the baseline.')
print(f'Exact signed savings: {savings} kg. The mission verdict reverses.')
print('Exact break-even days:', str(break_even[0]), 'and', str(break_even[1]))
print('The parameter change produces 0 kg change at calibration and 16 kg at the mission duration.')