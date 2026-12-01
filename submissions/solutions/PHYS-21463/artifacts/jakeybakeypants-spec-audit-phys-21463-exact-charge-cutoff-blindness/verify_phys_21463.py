from fractions import Fraction


def mass(charge, extra_charge=None):
    return 2 * abs(charge) - 1 if charge == extra_charge else 2 * abs(charge) + 1


def charge_table(cutoff, extra_charge=None):
    return tuple((q, mass(q, extra_charge)) for q in range(1, cutoff + 1))


def main():
    # Toy primitive charged spectra with charge-conjugate partners.
    # Fix the extremality convention to M_ext(q) = 2 * abs(q).
    # The example addresses the existential strict superextremality predicate.
    for cutoff in (10, 100, 1000, 10000):
        witness = cutoff + 1
        plain = charge_table(cutoff)
        modified = charge_table(cutoff, witness)
        mismatches = sum(a != b for a, b in zip(plain, modified))
        checked = sum(2 * q > m for q, m in plain)
        assert plain == modified and checked == 0
        # The baseline formula gives M(q) - M_ext(q) = 1 for every q.
        # The modified formula gives a gap of -1 at the added witness.
        base_gap = mass(witness) - 2 * witness
        new_gap = mass(witness, witness) - 2 * witness
        ratio = Fraction(2 * witness, mass(witness, witness))
        assert base_gap == 1 and new_gap == -1 and ratio > 1
        print(f'cutoff={cutoff} exact_row_mismatches={mismatches} '
              f'checked_superextremal_states={checked} '
              f'witness_charge={witness} baseline_gap={base_gap} '
              f'modified_gap={new_gap} modified_extremality_ratio={ratio}')
    print('Baseline existential predicate: false by the mass formula for all charges.')
    print('Modified existential predicate: true by the explicit out-of-range witness.')
    print('Any decision based solely on the checked table agrees on both spectra.')


if __name__ == '__main__':
    main()
