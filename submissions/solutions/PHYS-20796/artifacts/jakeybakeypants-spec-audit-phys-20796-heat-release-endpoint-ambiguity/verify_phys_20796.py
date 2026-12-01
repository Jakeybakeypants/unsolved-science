from fractions import Fraction


def score_trace(points):
    peak = max(rate for _, rate in points)
    total = sum(
        Fraction((t1 - t0) * (q0 + q1), 2)
        for (t0, q0), (t1, q1) in zip(points, points[1:])
    )
    return peak, total / 1000


# Synthetic piecewise-linear heat release rates in kW/m^2, with time in s.
# Both specimens have the same exposed area and initial mass per unit area.
control = [(0, 0), (100, 400), (200, 0), (500, 0)]
candidate = [(0, 0), (250, 200), (500, 0)]
energy_budget = 60  # MJ/m^2 of available chemical energy for either specimen

for trace in (control, candidate):
    assert all(rate >= 0 for _, rate in trace)
    assert all(t0 < t1 for (t0, _), (t1, _) in zip(trace, trace[1:]))
    assert trace[0] == (0, 0) and trace[-1] == (500, 0)

control_peak, control_total = score_trace(control)
candidate_peak, candidate_total = score_trace(candidate)
assert 0 < control_total < candidate_total <= energy_budget
peak_change_pct = 100 * (Fraction(candidate_peak, control_peak) - 1)
total_change_pct = 100 * (candidate_total / control_total - 1)
assert (peak_change_pct, total_change_pct) == (-50, 25)

# Zero-margin comparator rules illustrate two possible endpoint choices.
peak_rule_pass = candidate_peak < control_peak
total_rule_pass = candidate_total < control_total
assert peak_rule_pass and not total_rule_pass
print(f'Peak heat release rate: {control_peak} -> {candidate_peak} kW/m^2 ({float(peak_change_pct):+.1f}%)')
print(f'Total heat release: {control_total} -> {candidate_total} MJ/m^2 ({float(total_change_pct):+.1f}%)')
print(f'Lower-peak rule passes: {peak_rule_pass}; lower-total rule passes: {total_rule_pass}')