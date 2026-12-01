def deposited_mev(energy_mev, water_cm):
    # Approximate proton continuous-slowing-down range in water, in cm.
    scale, exponent = 0.0022, 1.77
    proton_range = scale * energy_mev ** exponent
    remaining_range = max(0.0, proton_range - water_cm)
    exit_energy = (remaining_range / scale) ** (1.0 / exponent)
    return energy_mev - exit_energy


def score(voltage_mv, spectrum, water_cm):
    transmitted, deposited = 0, 0.0
    for incident_mev, count in spectrum:
        # Radial protons in a static field: a positive potential rise of
        # one MV costs one MeV per proton. Use an ideal transparent electrode.
        if incident_mev <= voltage_mv:
            continue
        transmitted += count
        deposited += count * deposited_mev(incident_mev - voltage_mv, water_cm)
    return transmitted, deposited


def main():
    spectrum = ((90.0, 1000), (110.0, 1000))
    water_cm = 0.1
    baseline_n, baseline_e = score(0.0, spectrum, water_cm)
    candidate_n, candidate_e = score(100.0, spectrum, water_cm)
    count_reduction = 1.0 - candidate_n / baseline_n
    dose_ratio = candidate_e / baseline_e
    print('Illustrative proton benchmark: same incident spectrum and 1 mm water slab')
    print(f'Unpowered baseline: {baseline_n} transmitted, {baseline_e:.2f} MeV deposited')
    print(f'Powered candidate:  {candidate_n} transmitted, {candidate_e:.2f} MeV deposited')
    print(f'Transmitted-count reduction: {100 * count_reduction:.1f}%')
    print(f'Absorbed-dose ratio at fixed slab mass: {dose_ratio:.3f}x')
    assert count_reduction == 0.5
    assert dose_ratio > 3.0
    print('Rank reversal: the candidate beats the count baseline but worsens absorbed dose.')


if __name__ == '__main__':
    main()
