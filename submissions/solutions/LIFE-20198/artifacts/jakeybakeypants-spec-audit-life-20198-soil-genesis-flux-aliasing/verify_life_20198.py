from math import exp, isclose


def observe(weathering_rate, export_rate, time):
    initial = 100.0
    total_rate = weathering_rate + export_rate
    retained = initial * exp(-total_rate * time)
    total_loss = initial - retained
    dissolved = total_loss * weathering_rate / total_rate
    particulate = total_loss * export_rate / total_rate
    return retained, total_loss, dissolved, particulate


a = (0.09, 0.01)
b = (0.01, 0.09)
fit_times = (0.0, 1.0, 2.0, 5.0)
check_times = (0.5, 3.0, 7.0, 10.0)


def max_observed_difference(times):
    return max(abs(x - y) for t in times
               for x, y in zip(observe(*a, t)[:2], observe(*b, t)[:2]))


fit_gap = max_observed_difference(fit_times)
check_gap = max_observed_difference(check_times)
pa = observe(*a, 10.0)
pb = observe(*b, 10.0)
for retained, total_loss, dissolved, particulate in (pa, pb):
    assert isclose(retained + dissolved + particulate, 100.0)
    assert isclose(dissolved + particulate, total_loss)
assert fit_gap == check_gap == 0.0
assert isclose(pa[2] / pb[2], 9.0)

# Both aggregate observables depend only on the sum of the two rates.
# Their sensitivity columns are identical. A dissolved measurement adds
# a nonzero derivative along the otherwise invisible contrast (1, -1).
t = 10.0
s = sum(a)
stock_derivative = -100.0 * t * exp(-s * t)
contrast_derivative = pa[1] / s
augmented_det = -stock_derivative * contrast_derivative
assert stock_derivative != 0.0 and augmented_det > 0.0
print(f'Fit times: max stock or bulk-export difference = {fit_gap:.12g}')
print(f'Independent check times: max stock or bulk-export difference = {check_gap:.12g}')
print(f'At time 10: bulk export = {pa[1]:.6f}; dissolved export A = {pa[2]:.6f}, B = {pb[2]:.6f}')
print(f'Dissolved export ratio A/B = {pa[2] / pb[2]:.1f}; both scenarios conserve tracer mass')
print(f'Aggregate sensitivity rank = 1; stock-plus-dissolved determinant = {augmented_det:.6f} (rank 2)')
