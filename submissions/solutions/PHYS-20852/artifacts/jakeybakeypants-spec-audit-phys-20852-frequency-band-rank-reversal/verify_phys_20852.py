from math import hypot, sqrt

# Base-excited system: m*x'' + c*(x' - y') + k*(x - y) = 0.
# Score the steady-state absolute displacement ratio |X/Y|.
m, k = 1.0, 100.0
omega_n = sqrt(k / m)


def transmissibility(r, c):
    d = c * r / (m * omega_n)
    return hypot(1.0, d) / hypot(1.0 - r * r, d)


def peak_score(c, lo, hi):
    # For u = r squared, the derivative of T squared has sign 2 - 2*u - a*u*u.
    a = (c / (m * omega_n)) ** 2
    r_peak = sqrt(2.0 / (1.0 + sqrt(1.0 + 2.0 * a)))
    return transmissibility(min(hi, max(lo, r_peak)), c)


baseline, candidate = 4.0, 1.0
assert min(baseline, candidate) > 0.0
print(f'Both passive designs: m={m:g} kg, k={k:g} N/m, omega_n={omega_n:g} rad/s')
print(f'Baseline damping={baseline:g} N*s/m; candidate damping={candidate:g} N*s/m')
print('Metric: exact maximum of |X/Y| over the specified frequency band; lower is better.')
upper = [peak_score(c, 4.0, 5.0) for c in (baseline, candidate)]
full = [peak_score(c, 0.5, 5.0) for c in (baseline, candidate)]
print(f'40 to 50 rad/s: baseline={upper[0]:.6f}, candidate={upper[1]:.6f}; candidate improves by {100 * (1 - upper[1] / upper[0]):.2f}%')
print(f'5 to 50 rad/s: baseline={full[0]:.6f}, candidate={full[1]:.6f}; candidate is {full[1] / full[0]:.2f}x worse')
assert upper[1] < 0.6 * upper[0]
assert full[1] > 3.5 * full[0]
print('Verified rank reversal: adding the resonance region reverses the result without changing the model, baseline, candidate, or scoring formula.')
