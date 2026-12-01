from math import exp


TOTAL_CENTERS = 0.01  # mol/L, active plus dormant


def observables(k_prop, k_activate, k_deactivate, initial_monomer, time):
    # Start the active and dormant populations at exchange equilibrium.
    # Propagation consumes monomer but does not change either population count.
    fraction = k_activate / (k_activate + k_deactivate)
    active = TOTAL_CENTERS * fraction
    monomer = initial_monomer * exp(-k_prop * active * time)
    return monomer, 1.0 - monomer / initial_monomer, k_prop * active * monomer, active


def main():
    # k_prop in L/(mol s); activation and deactivation in 1/s.
    model_a = (80.0, 1.0, 9.0)
    model_b = (10.0, 8.0, 2.0)
    errors = [0.0, 0.0, 0.0]
    count = 0
    for initial_monomer in (0.25, 0.5, 1.0, 2.0):
        for step in range(501):
            time = step / 10.0
            a = observables(*model_a, initial_monomer, time)
            b = observables(*model_b, initial_monomer, time)
            for i in range(3):
                errors[i] = max(errors[i], abs(a[i] - b[i]))
            count += 1
    active_a = observables(*model_a, 1.0, 0.0)[3]
    active_b = observables(*model_b, 1.0, 0.0)[3]
    print(f'Compared {count} time/concentration pairs')
    print(f'Max monomer difference: {errors[0]:.3e} mol/L')
    print(f'Max conversion difference: {errors[1]:.3e}')
    print(f'Max consumption-rate difference: {errors[2]:.3e} mol/(L s)')
    print(f'Effective decay constants: {model_a[0] * active_a:.6f} and {model_b[0] * active_b:.6f} 1/s')
    print(f'Intrinsic propagation constants: {model_a[0]:g} and {model_b[0]:g} L/(mol s)')
    print(f'Active fractions: {active_a / TOTAL_CENTERS:.1%} and {active_b / TOTAL_CENTERS:.1%}')
    print(f'Active-center concentrations: {active_a:.3f} and {active_b:.3f} mol/L')
    assert max(errors) < 1e-14
    assert abs(active_b / active_a - 8.0) < 1e-14
    print('PASS: bulk kinetics cannot distinguish the two models, but an active-center measurement can.')


if __name__ == '__main__':
    main()
