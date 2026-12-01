from math import cos, pi, sqrt


def rms(values):
    return sqrt(sum(value * value for value in values) / len(values))


omega = 2 * pi
sample_times = range(5)
reference = [cos(omega * t) for t in sample_times]
wrong_model = [cos(2 * omega * t) for t in sample_times]

# Public baseline for this example: forward Euler on the correct equation.
steps_per_second = 64
h = 1 / steps_per_second
x, v = 1.0, 0.0
baseline = [x]
for step in range(1, 4 * steps_per_second + 1):
    x, v = x + h * v, v - h * omega**2 * x
    if step % steps_per_second == 0:
        baseline.append(x)

baseline_score = rms([a - b for a, b in zip(baseline, reference)])
wrong_score = rms([a - b for a, b in zip(wrong_model, reference)])
midpoints = [t + 0.5 for t in range(4)]
midpoint_score = rms([cos(2 * omega * t) - cos(omega * t) for t in midpoints])
residual_at_zero = abs(-4 * omega**2 + omega**2)

print(f'Integer-time displacement RMSE, correct-equation Euler baseline: {baseline_score:.12g}')
print(f'Integer-time displacement RMSE, wrong-stiffness model: {wrong_score:.12g}')
print(f'Midpoint displacement RMSE, wrong-stiffness model: {midpoint_score:.12g}')
print(f'Correct-equation residual magnitude at t=0: {residual_at_zero:.12g}')
assert wrong_score < 1e-12 < baseline_score
assert abs(midpoint_score - 2.0) < 1e-12
assert residual_at_zero > 100
