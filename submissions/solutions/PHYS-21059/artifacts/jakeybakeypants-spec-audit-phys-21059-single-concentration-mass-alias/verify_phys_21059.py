from fractions import Fraction as F


def zimm_response(mass, a2, concentration):
    return F(1, mass) + 2 * a2 * concentration


def main():
    scored_c = F(1, 500)
    held_out_c = F(1, 2000)
    truth = (100000, F(1, 2000))
    alias = (200000, F(7, 4000))
    baseline = (125000, F(1, 2000))

    target = zimm_response(*truth, scored_c)
    baseline_loss = (zimm_response(*baseline, scored_c) - target) ** 2
    alias_loss = (zimm_response(*alias, scored_c) - target) ** 2
    mass_error = F(abs(alias[0] - truth[0]), truth[0])
    held_out_target = zimm_response(*truth, held_out_c)
    held_out_alias = zimm_response(*alias, held_out_c)
    held_out_error = abs(held_out_alias - held_out_target) / held_out_target

    recovered_a2 = (target - held_out_target) / (2 * (scored_c - held_out_c))
    recovered_mass = 1 / (target - 2 * recovered_a2 * scored_c)

    assert baseline_loss == F(4, 10**12)
    assert alias_loss == 0
    assert mass_error == 1
    assert held_out_error == F(5, 14)
    assert (recovered_mass, recovered_a2) == truth

    print('Synthetic benchmark permitted by the written criteria; not a test of a deployed adapter.')
    print(f'Scored concentration: {float(scored_c):.4f} g/mL; target Kc/R(0): {float(target):.6e} mol/g')
    print(f'Scored squared error: illustrative baseline={float(baseline_loss):.3e}, aliased candidate={float(alias_loss):.3e}')
    print(f'True Mw={truth[0]} g/mol; candidate Mw={alias[0]} g/mol; relative error={float(mass_error):.1%}')
    print(f'At {float(held_out_c):.4f} g/mL: true Kc/R(0)={float(held_out_target):.6e}, candidate={float(held_out_alias):.6e} mol/g; relative error={float(held_out_error):.2%}')
    print(f'Two distinct concentrations recover Mw={recovered_mass} g/mol and A2={recovered_a2} mL mol/g^2 exactly.')


if __name__ == '__main__':
    main()
