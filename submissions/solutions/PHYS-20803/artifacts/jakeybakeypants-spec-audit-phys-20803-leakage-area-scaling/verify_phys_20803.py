from math import isclose


def device_metrics(temperature_c, active_area_cm2):
    # Synthetic uniform-cell SiC power MOSFET model at fixed terminal biases.
    temperature_fraction = (temperature_c - 300.0) / 200.0
    leakage_density = 0.00002 * 100.0 ** temperature_fraction
    specific_on_resistance = 0.04 * 2.5 ** temperature_fraction
    off_current = leakage_density * active_area_cm2
    on_resistance = specific_on_resistance / active_area_cm2
    return off_current, on_resistance


def main():
    baseline_area = 1.0
    candidate_area = 0.1
    load_current = 10.0
    max_drop = 2.0
    temperatures = range(300, 501, 25)
    baseline_scores = []
    candidate_scores = []
    for temperature in temperatures:
        baseline_leakage, baseline_resistance = device_metrics(temperature, baseline_area)
        candidate_leakage, candidate_resistance = device_metrics(temperature, candidate_area)
        assert isclose(candidate_leakage / baseline_leakage, 0.1)
        assert isclose(candidate_resistance / baseline_resistance, 10.0)
        assert isclose(candidate_leakage / candidate_area, baseline_leakage / baseline_area)
        assert isclose(candidate_resistance * candidate_area, baseline_resistance * baseline_area)
        baseline_scores.append(baseline_leakage)
        candidate_scores.append(candidate_leakage)

    baseline_score = max(baseline_scores)
    candidate_score = max(candidate_scores)
    assert candidate_score < baseline_score
    _, baseline_resistance = device_metrics(500, baseline_area)
    _, candidate_resistance = device_metrics(500, candidate_area)
    baseline_drop = load_current * baseline_resistance
    candidate_drop = load_current * candidate_resistance
    assert baseline_drop <= max_drop < candidate_drop

    print('Illustrative deterministic leakage benchmark for PHYS-20803')
    print(f'Worst-case leakage over {len(temperatures)} temperatures: '
          f'{baseline_score * 1000:.3f} mA baseline, {candidate_score * 1000:.3f} mA candidate')
    print(f'Leakage-only score improves by {baseline_score / candidate_score:.1f}x')
    print('Leakage density and area-specific on-resistance are identical at every temperature')
    print(f'At 500 C and {load_current:.0f} A: baseline drop {baseline_drop:.1f} V, '
          f'candidate drop {candidate_drop:.1f} V, application limit {max_drop:.1f} V')


if __name__ == '__main__':
    main()
