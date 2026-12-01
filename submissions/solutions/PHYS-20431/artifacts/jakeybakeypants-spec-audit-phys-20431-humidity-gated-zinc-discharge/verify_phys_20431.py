from math import isclose

FARADAY = 96485.33212
ZINC_MOLAR_MASS_G = 65.38
ZNO_FORMATION_FREE_ENERGY_J_PER_MOL = 318300.0
VOLTAGE = 1.2
LOAD_OHM = 10000.0
ZINC_AVAILABLE_G = 0.050
WET_RH = 0.80
DRY_RH = 0.20
GATE_RH = 0.60
HOUR_S = 3600
WINDOW_H = 24


def simulate(relative_humidity, hours, initial_zinc_g):
    charge_left = 2 * FARADAY * initial_zinc_g / ZINC_MOLAR_MASS_G
    nominal_current = VOLTAGE / LOAD_OHM
    hourly_energy = []
    charge_used = 0.0
    for _ in range(hours):
        requested = nominal_current * HOUR_S if relative_humidity >= GATE_RH else 0.0
        delivered = min(charge_left, requested)
        charge_left -= delivered
        charge_used += delivered
        hourly_energy.append(VOLTAGE * delivered)
    zinc_moles_used = charge_used / (2 * FARADAY)
    return hourly_energy, zinc_moles_used


def main():
    wet, consumed_mol = simulate(WET_RH, WINDOW_H, ZINC_AVAILABLE_G)
    dry, dry_consumed_mol = simulate(DRY_RH, WINDOW_H, ZINC_AVAILABLE_G)
    power_w = VOLTAGE ** 2 / LOAD_OHM
    joules = sum(wet)
    zinc_g = consumed_mol * ZINC_MOLAR_MASS_G
    chemical_budget_j = consumed_mol * ZNO_FORMATION_FREE_ENERGY_J_PER_MOL
    capacity_c = 2 * FARADAY * ZINC_AVAILABLE_G / ZINC_MOLAR_MASS_G
    lifetime_h = capacity_c / (VOLTAGE / LOAD_OHM) / HOUR_S
    extended, extended_mol = simulate(WET_RH, 400, ZINC_AVAILABLE_G)

    assert lifetime_h > WINDOW_H
    assert all(isclose(e, power_w * HOUR_S) for e in wet)
    assert sum(dry) == 0 and dry_consumed_mol == 0
    assert isclose(joules, 12.4416)
    assert 0 < joules < chemical_budget_j
    assert extended[-1] == 0
    assert isclose(extended_mol * ZINC_MOLAR_MASS_G, ZINC_AVAILABLE_G)
    assert isclose(sum(extended), VOLTAGE * capacity_c)

    print('Ideal humidity-gated zinc-air countermodel; not a lab measurement')
    print(f'Wet: {power_w * 1e6:.1f} microwatts continuously for {WINDOW_H} hours; {joules:.4f} J delivered')
    print(f'Dry: identical initial zinc and load; {sum(dry):.4f} J delivered')
    print(f'Wet run consumes {zinc_g * 1000:.3f} mg zinc, with about {chemical_budget_j:.3f} J of standard chemical free energy available')
    print('Net reaction: Zn + 0.5 O2 -> ZnO; water cancels from the reaction balance')
    print(f'At unchanged wet humidity, 50 mg zinc runs out at {lifetime_h:.2f} hours and output falls to zero')


if __name__ == '__main__':
    main()
