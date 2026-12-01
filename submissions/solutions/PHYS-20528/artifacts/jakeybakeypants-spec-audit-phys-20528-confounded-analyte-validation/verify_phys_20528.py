from random import Random


def fit_line(xs, ys):
    xbar = sum(xs) / len(xs)
    ybar = sum(ys) / len(ys)
    slope = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys)) / sum((x - xbar) ** 2 for x in xs)
    intercept = ybar - slope * xbar
    residual = sum((y - intercept - slope * x) ** 2 for x, y in zip(xs, ys))
    total = sum((y - ybar) ** 2 for y in ys)
    return intercept, slope, 1 - residual / total


def current(analyte, interferent, spike, noise):
    return 0.4 + 0.8 * (analyte + spike + interferent) + noise


def main():
    rng = Random(20528)
    calibration = list(range(0, 21, 2)) * 8
    blank, sensitivity, calibration_r2 = fit_line(
        calibration, [current(a, 0, 0, rng.gauss(0, 0.01)) for a in calibration]
    )
    held_out = list(range(1, 20, 2)) * 8
    errors = [(current(a, 0, 0, rng.gauss(0, 0.01)) - blank) / sensitivity - a for a in held_out]
    rmse = (sum(e * e for e in errors) / len(errors)) ** 0.5

    spikes = [0, 2, 4, 6, 8] * 8
    noise = [rng.gauss(0, 0.01) for _ in spikes]
    analyte_only = [current(10, 0, s, e) for s, e in zip(spikes, noise)]
    interferent_only = [current(0, 10, s, e) for s, e in zip(spikes, noise)]
    max_difference = max(abs(a - b) for a, b in zip(analyte_only, interferent_only))
    offset, spike_slope, spike_r2 = fit_line(spikes, interferent_only)
    reported = (offset - blank) / spike_slope
    recovery = 100 * spike_slope / sensitivity
    error_floor = abs(10 - 0) / 2

    print('Synthetic single-potential amperometry; concentrations in uM')
    print(f'Clean calibration R^2: {calibration_r2:.6f}; held-out clean RMSE: {rmse:.4f} uM')
    print(f'Standard addition R^2: {spike_r2:.6f}; apparent incremental recovery: {recovery:.2f}%')
    print(f'Max trace difference for truth (10, 0) versus (0, 10): {max_difference:.1f} uA')
    print(f'Reported analyte for both samples: {reported:.3f} uM; one contains zero analyte')
    print(f'Worst-case absolute error lower bound for any common point estimate: {error_floor:.1f} uM')
    assert calibration_r2 > 0.999 and rmse < 0.03
    assert spike_r2 > 0.999 and 99 < recovery < 101
    assert max_difference == 0 and abs(reported - 10) < 0.05
    assert max(abs(reported - 10), abs(reported)) >= error_floor


if __name__ == '__main__':
    main()
