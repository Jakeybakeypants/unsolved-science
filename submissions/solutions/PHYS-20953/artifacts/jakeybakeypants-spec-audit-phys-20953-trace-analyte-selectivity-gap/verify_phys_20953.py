from statistics import mean, stdev

# Concentrations are in ng/L. Signals use normalized detector units.
SPIKES = (0, 5, 10, 20)
OFFSETS = (-0.1, 0.0, 0.1)
MATRICES = ((1, 100), (100, 1))


def primary(analyte, interferent, spike, noise):
    return analyte + interferent + spike + noise


def observe(analyte, interferent):
    return tuple(tuple(primary(analyte, interferent, spike, noise) for noise in OFFSETS) for spike in SPIKES)


# A clean blank and clean analyte calibrators establish baseline and gain.
calibration = tuple(mean(row) for row in observe(0, 0))
baseline = calibration[0]
gain = (calibration[-1] - baseline) / SPIKES[-1]
assert baseline == 0 and gain == 1

first, second = (observe(*matrix) for matrix in MATRICES)
assert first == second
max_difference = max(abs(x - y) for row1, row2 in zip(first, second) for x, y in zip(row1, row2))
print(f'Max difference across {len(SPIKES) * len(OFFSETS)} primary readings: {max_difference:g}')

for analyte, interferent in MATRICES:
    readings = observe(analyte, interferent)
    averages = tuple(mean(row) for row in readings)
    estimated = (averages[0] - baseline) / gain
    predicted = tuple(baseline + gain * (estimated + spike) for spike in SPIKES)
    ss_res = sum((y - p) ** 2 for y, p in zip(averages, predicted))
    ss_tot = sum((y - mean(averages)) ** 2 for y in averages)
    r_squared = 1 - ss_res / ss_tot
    recovery = 100 * (averages[-1] - averages[0]) / (gain * SPIKES[-1])
    cv = 100 * stdev(readings[0]) / averages[0]
    rel_error = 100 * abs(estimated - analyte) / analyte
    assert estimated == 101 and r_squared == 1 and recovery == 100 and cv < 0.1
    print(f'True A={analyte:g}; reported A={estimated:g} ng/L; R^2={r_squared:g}; recovery={recovery:g}%; repeatability CV={cv:.4f}%; relative error={rel_error:g}%')
    # A second calibrated channel with a different response ratio resolves A.
    secondary = 2 * analyte + interferent
    resolved = secondary - averages[0]
    assert resolved == analyte
    print(f'  Selective estimate from two independent response equations: {resolved:g} ng/L')

lower_bound = abs(MATRICES[1][0] - MATRICES[0][0]) / 2
print(f'Any single estimate from the identical primary data has worst-case absolute error >= {lower_bound:g} ng/L over these two samples.')
