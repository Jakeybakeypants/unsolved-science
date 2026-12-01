from fractions import Fraction as F

N = 100
TREATED = (80, 40)
CONTROLS = {
    'constant treatment benefit': (60, 20),
    'benefit reverses by site': (20, 60),
}


def brier(counts, predictions):
    return sum(k * (1 - p) ** 2 + (N - k) * p ** 2
               for k, p in zip(counts, predictions)) / (N * len(counts))


def benchmark_inputs(control):
    return TREATED, sum(control)


def site_effects(control):
    return tuple(F(t - c, N) for t, c in zip(TREATED, control))


def main():
    first, second = CONTROLS.values()
    assert benchmark_inputs(first) == benchmark_inputs(second)
    pooled_treated = F(sum(TREATED), 2 * N)
    pooled_control = F(sum(first), 2 * N)
    baseline = brier(TREATED, (pooled_treated,) * 2)
    candidate = brier(TREATED, tuple(F(k, N) for k in TREATED))
    assert (baseline, candidate) == (F(6, 25), F(1, 5))
    assert site_effects(first) == (F(1, 5), F(1, 5))
    assert site_effects(second) == (F(3, 5), F(-1, 5))
    print('Synthetic benchmark allowed by the written criteria; not the pending adapter.')
    print(f'Both worlds: treated responses by site = 80%, 40%; pooled control = {pooled_control:.0%}.')
    print(f'Both worlds: pooled treatment effect = {pooled_treated - pooled_control:+.0%}.')
    print(f'Treated response Brier score: pooled baseline {float(baseline):.3f}, site model {float(candidate):.3f}.')
    for label, control in CONTROLS.items():
        a, b = site_effects(control)
        print(f'{label}: site effects = {a:+.0%}, {b:+.0%}; site A minus B = {a - b:+.0%}.')


if __name__ == '__main__':
    main()
