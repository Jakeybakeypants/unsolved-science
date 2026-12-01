from math import log1p, sqrt


def voltage(j, resistance, thickness_ratio=1.0):
    membrane, contact = resistance
    return (1.05 - 0.055 * log1p(j / 0.02)
            + 0.035 * log1p(-j / 2.5)
            - j * (thickness_ratio * membrane + contact))


def rmse(currents, candidate, reference, thickness_ratio=1.0):
    squared = [(voltage(j, candidate, thickness_ratio)
                - voltage(j, reference, thickness_ratio)) ** 2
               for j in currents]
    return sqrt(sum(squared) / len(squared))


def main():
    # Illustrative fuel-cell model: current density in A/cm^2,
    # area-specific resistances in ohm cm^2, and voltage in V.
    reference = (0.12, 0.04)
    candidate = (0.04, 0.12)
    baseline = (0.12, 0.06)
    nominal_currents = [i / 50 for i in range(1, 101)]
    held_out_currents = [(i + 0.5) / 50 for i in range(100)]
    nominal_candidate = rmse(nominal_currents, candidate, reference)
    nominal_baseline = rmse(nominal_currents, baseline, reference)
    held_out_candidate = rmse(held_out_currents, candidate, reference)
    thin_candidate = rmse(nominal_currents, candidate, reference, 0.5)
    thin_baseline = rmse(nominal_currents, baseline, reference, 0.5)
    j = 1.5
    true_gain = voltage(j, reference, 0.5) - voltage(j, reference)
    claimed_gain = voltage(j, candidate, 0.5) - voltage(j, candidate)
    assert nominal_candidate < 1e-12 and nominal_baseline > 0.02
    assert held_out_candidate < 1e-12
    assert abs(thin_candidate / thin_baseline - 2.0) < 1e-12
    assert abs(true_gain - 0.09) < 1e-12
    assert abs(claimed_gain - 0.03) < 1e-12
    print(f'Nominal RMSE, candidate vs baseline: {nominal_candidate:.9f} vs {nominal_baseline:.9f} V')
    print(f'New currents at nominal thickness, candidate RMSE: {held_out_candidate:.9f} V')
    print(f'Half-thickness RMSE, candidate vs baseline: {thin_candidate:.9f} vs {thin_baseline:.9f} V')
    print(f'Voltage gain at {j:g} A/cm^2, reference vs candidate: {true_gain:.3f} vs {claimed_gain:.3f} V')
    print('Result: strict nominal benchmark win, reversed by a material intervention.')


if __name__ == '__main__':
    main()
