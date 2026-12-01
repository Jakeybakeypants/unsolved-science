from math import hypot, pi, sin, sqrt

CELLS = 64
END_TIME = 88.0


def coupling(courant, mode):
    return 2.0 * courant * sin(pi * mode / CELLS)


def spectral_radius(a):
    trace = 2.0 - a * a
    if abs(trace) <= 2.0:
        return 1.0
    return (abs(trace) + sqrt(trace * trace - 4.0)) / 2.0


def peak_amplification(courant, mode, steps):
    # One Fourier block of the periodic 1D Yee scheme in real phase coordinates.
    a = coupling(courant, mode)
    electric, magnetic = 1.0, 0.0
    peak = 1.0
    for _ in range(steps):
        magnetic -= a * electric
        electric += a * magnetic
        peak = max(peak, hypot(electric, magnetic))
    return peak


baseline, candidate = 0.8, 1.1
baseline_steps = round(END_TIME / baseline)
candidate_steps = round(END_TIME / candidate)
assert abs(baseline_steps * baseline - END_TIME) < 1e-12
assert abs(candidate_steps * candidate - END_TIME) < 1e-12

low_mode = 4
nyquist_mode = CELLS // 2
baseline_low = peak_amplification(baseline, low_mode, baseline_steps)
candidate_low = peak_amplification(candidate, low_mode, candidate_steps)
baseline_high = peak_amplification(baseline, nyquist_mode, baseline_steps)
candidate_high = peak_amplification(candidate, nyquist_mode, candidate_steps)

# Illustrative score permitted by the written criteria: minimize grid updates
# at equal physical time, subject to a bounded trajectory on one fixed input.
baseline_updates = CELLS * baseline_steps
candidate_updates = CELLS * candidate_steps
assert baseline_low < 1.3 and candidate_low < 1.3
assert candidate_updates < baseline_updates
assert all(spectral_radius(coupling(baseline, mode)) == 1.0
           for mode in range(nyquist_mode + 1))
assert spectral_radius(coupling(candidate, low_mode)) == 1.0
candidate_radius = spectral_radius(coupling(candidate, nyquist_mode))
assert candidate_radius > 2.4
assert baseline_high < 3.01 and candidate_high > 1e29

print(f'Equal physical end time: {END_TIME:g} with wave speed and grid spacing both 1')
print(f'Fixed mode {low_mode} peak norm: baseline {baseline_low:.6f}, candidate {candidate_low:.6f}')
print(f'Grid updates: baseline {baseline_updates}, candidate {candidate_updates} '
      f'({1.0 - candidate_updates / baseline_updates:.2%} fewer)')
print(f'Nyquist peak norm: baseline {baseline_high:.6f}, candidate {candidate_high:.6e}')
print(f'Candidate Nyquist spectral radius: {candidate_radius:.9f}')
