def main():
    pressure_pa = 1_000_000.0
    temperature_k = 298.15
    molar_mass_g = 2.01588
    gas_constant = 8.314462618
    dry_sample_g = 0.100
    density_g_ml = pressure_pa * molar_mass_g / (gas_constant * temperature_k) * 1e-6

    def scores(void_ml, excess_g):
        bulk_g = density_g_ml * void_ml
        total_g = bulk_g + excess_g
        gross = 100 * total_g / dry_sample_g
        corrected = 100 * (total_g - bulk_g) / dry_sample_g
        return gross, corrected

    cases = [
        ('Illustrative adsorbing baseline', 1.0, 0.001),
        ('Same adsorber with more void', 10.0, 0.001),
        ('Nonadsorbing candidate', 10.0, 0.0),
    ]
    print('Ideal-gas counterexample at 1 MPa and 298.15 K; not an adapter test')
    print(f'Bulk hydrogen density: {1000 * density_g_ml:.6f} mg/mL')
    results = []
    for name, void_ml, excess_g in cases:
        gross, corrected = scores(void_ml, excess_g)
        results.append((gross, corrected))
        print(f'{name}: void={void_ml:g} mL, gross={gross:.4f} g/100 g dry solid, excess={corrected:.4f} g/100 g dry solid')
    baseline, padded, candidate = results
    print(f'Nonadsorbing candidate scores {candidate[0] / baseline[0]:.3f} times the baseline under the gross metric')
    assert candidate[0] > baseline[0] and candidate[1] < baseline[1]
    assert padded[0] > baseline[0] and abs(padded[1] - baseline[1]) < 1e-12
    print('PASS: added void alone raises gross score, and a nonsorbing candidate reverses the ranking.')


if __name__ == '__main__':
    main()
