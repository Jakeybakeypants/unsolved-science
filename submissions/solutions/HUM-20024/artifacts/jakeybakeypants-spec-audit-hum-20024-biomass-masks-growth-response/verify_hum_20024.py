from math import exp, isclose


def cohort(day, growth_rate, mortality_rate):
    survival = exp(-mortality_rate * day)
    survivor_mass = exp(growth_rate * day)
    return survival, survivor_mass, survival * survivor_mass


def main():
    control = (0.10, 0.10)
    faster_growth = (0.15, 0.15)
    slower_growth = (0.05, 0.05)
    max_gap = 0.0
    for step in range(101):
        day = step / 10
        baseline = cohort(day, *control)[2]
        for treatment in (faster_growth, slower_growth):
            total = cohort(day, *treatment)[2]
            max_gap = max(max_gap, abs(total - baseline))
            assert isclose(total, baseline, rel_tol=0.0, abs_tol=1e-12)

    control_survival, control_mass, _ = cohort(10, *control)
    fast_survival, fast_mass, _ = cohort(10, *faster_growth)
    slow_survival, slow_mass, _ = cohort(10, *slower_growth)
    fast_effect = fast_mass / control_mass - 1
    slow_effect = slow_mass / control_mass - 1
    assert fast_effect > 0.64 and slow_effect < -0.39
    assert fast_survival < control_survival < slow_survival
    print(f'Maximum treatment-control biomass gap across 101 time points: {max_gap:.3g}')
    print(f'Day 10 mass per survivor versus control: {fast_effect:+.2%} or {slow_effect:+.2%}')
    print(f'Day 10 survival: control {control_survival:.2%}, faster growth {fast_survival:.2%}, slower growth {slow_survival:.2%}')


if __name__ == '__main__':
    main()
