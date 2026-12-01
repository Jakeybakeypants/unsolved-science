from math import exp, sqrt


def rmse(a, b):
    return sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)) / len(a))


def simulate(k, times):
    # One-compartment fasting model: V * dG/dt = P - V * k * G.
    # Production P has a constant term and an exponentially decaying term.
    volume, decay, initial = 2.0, 1.0 / 120.0, 90.0
    p0 = volume * k * 50.0
    p1 = volume * (k - decay) * 40.0
    steady = p0 / (volume * k)
    amplitude = p1 / (volume * (k - decay))
    glucose = [steady + amplitude * exp(-decay * t) + (initial - steady - amplitude) * exp(-k * t) for t in times]
    production = [p0 + p1 * exp(-decay * t) for t in times]
    disposal = [volume * k * g for g in glucose]
    assert min(production) > 0 and min(disposal) > 0
    return glucose, production


def main():
    times = list(range(0, 241, 15))
    observed = [50.0 + 40.0 * exp(-t / 120.0) for t in times]
    baseline = [observed[0]] * len(times)
    glucose_a, flux_a = simulate(0.012, times)
    glucose_b, flux_b = simulate(0.024, times)
    baseline_score = rmse(baseline, observed)
    score_a, score_b = rmse(glucose_a, observed), rmse(glucose_b, observed)
    gap = rmse(flux_a, flux_b)
    midpoint = [(a + b) / 2 for a, b in zip(flux_a, flux_b, strict=True)]
    bound = gap / 2
    midpoint_error = max(rmse(midpoint, flux_a), rmse(midpoint, flux_b))
    assert baseline_score > 20 and max(score_a, score_b) < 1e-10
    assert gap > 1.0 and abs(midpoint_error - bound) < 1e-12
    print('Illustrative benchmark allowed by the catalog criterion; not the pending adapter.')
    print(f'Glucose RMSE in mg/dL: baseline={baseline_score:.6f}, A={score_a:.3g}, B={score_b:.3g}')
    print(f'Initial production in mg/kg/min: A={flux_a[0]:.3f}, B={flux_b[0]:.3f}')
    print(f'Production trajectory separation in mg/kg/min, RMSE={gap:.6f}')
    print(f'Exact worst-case RMSE bound for a single glucose-only production estimate over these two worlds: {bound:.6f} mg/kg/min')


if __name__ == '__main__':
    main()
