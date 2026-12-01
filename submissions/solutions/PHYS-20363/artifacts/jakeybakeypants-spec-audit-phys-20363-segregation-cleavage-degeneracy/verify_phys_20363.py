from math import exp


def coverage(chemical_potential_ev, binding_ev, thermal_energy_ev):
    return 1.0 / (1.0 + exp(-(chemical_potential_ev + binding_ev) / thermal_energy_ev))


def cleavage_work(clean_work, site_density, occupancy, boundary_binding_ev, surface_binding_ev):
    joules_per_ev = 1.602176634e-19
    return clean_work + site_density * occupancy * (boundary_binding_ev - surface_binding_ev) * joules_per_ev


def main():
    boundary_binding_ev = 0.5
    thermal_energy_ev = 0.05
    clean_work = 2.0
    site_density = 1e19
    models = {"strengthening": 0.1, "embrittling": 0.9}
    chemical_potentials = [-1.0 + index / 100 for index in range(101)]
    isotherms = {
        name: [coverage(mu, boundary_binding_ev, thermal_energy_ev) for mu in chemical_potentials]
        for name in models
    }
    max_coverage_gap = max(abs(a - b) for a, b in zip(isotherms["strengthening"], isotherms["embrittling"]))
    half_coverage = coverage(-boundary_binding_ev, boundary_binding_ev, thermal_energy_ev)
    work = {
        name: cleavage_work(clean_work, site_density, half_coverage, boundary_binding_ev, surface_binding_ev)
        for name, surface_binding_ev in models.items()
    }
    work_gap = work["strengthening"] - work["embrittling"]
    print("Synthetic fixed-solute-inventory cleavage model")
    print(f"Maximum segregation coverage difference across {len(chemical_potentials)} conditions: {max_coverage_gap:.12g}")
    print(f"Coverage at the cleavage condition: {half_coverage:.3f}")
    for name, value in work.items():
        print(f"{name}: W_sep = {value:.6f} J/m^2, change from clean = {value - clean_work:+.6f} J/m^2")
    print(f"Separation work difference: {work_gap:.6f} J/m^2")
    assert max_coverage_gap == 0.0
    assert half_coverage == 0.5
    assert work["embrittling"] < clean_work < work["strengthening"]
    assert work_gap > 0.64


if __name__ == "__main__":
    main()
