def absorbance(concentration, path_length, absorptivity):
    return concentration * path_length * absorptivity


def max_error(concentrations, reference, candidate):
    return max(abs(absorbance(c, *reference) - absorbance(c, *candidate)) for c in concentrations)


def main():
    # Synthetic microfluidic optical assay. Concentration is in mM and path length is in micrometres.
    reference = (16.0, 1.0 / 128.0)
    candidate = (64.0, 1.0 / 512.0)
    screening = (0.0, 0.5, 1.0, 2.0, 4.0)
    confirmation = (0.25, 0.75, 1.5, 3.0)

    screening_error = max_error(screening, reference, candidate)
    confirmation_error = max_error(confirmation, reference, candidate)
    absorptivity_ratio = reference[1] / candidate[1]

    measured_path_length = 32.0
    concentration = 2.0
    reference_transfer = absorbance(concentration, measured_path_length, reference[1])
    candidate_transfer = absorbance(concentration, measured_path_length, candidate[1])
    transfer_error = abs(candidate_transfer - reference_transfer) / reference_transfer

    assert screening_error == confirmation_error == 0.0
    assert absorptivity_ratio == 4.0
    assert reference_transfer == 0.5 and candidate_transfer == 0.125
    assert transfer_error == 0.75

    print(f'Maximum screening residual across {len(screening)} concentrations: {screening_error:.6f}')
    print(f'Maximum confirmation residual across {len(confirmation)} disjoint concentrations: {confirmation_error:.6f}')
    print(f'Both models identify the same effective slope: {reference[0] * reference[1]:.6f} per mM')
    print(f'Reference absorptivity divided by candidate absorptivity: {absorptivity_ratio:.1f}')
    print(f'At an independently measured 32 micrometre path: reference {reference_transfer:.3f}, candidate {candidate_transfer:.3f}, relative error {transfer_error:.0%}')


if __name__ == '__main__':
    main()
