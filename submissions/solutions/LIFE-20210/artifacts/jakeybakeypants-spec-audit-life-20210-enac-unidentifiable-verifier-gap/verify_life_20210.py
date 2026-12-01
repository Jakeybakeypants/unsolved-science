import json
import math


def open_probability(na_o_mm: float, po_max: float, k_si_mm: float, hill_h: float) -> float:
    return po_max / (1.0 + (na_o_mm / k_si_mm) ** hill_h)


def macro_current_pa(
    n_channels: float,
    po_max: float,
    k_si_mm: float,
    hill_h: float,
    gamma_ps: float,
    e_na_mv: float,
    v_mv: float,
    na_o_mm: float,
) -> float:
    po = open_probability(na_o_mm, po_max, k_si_mm, hill_h)
    single_current_pa = gamma_ps * 1e-3 * (v_mv - e_na_mv)
    return n_channels * po * single_current_pa


def current_variance_pa2(
    n_channels: float,
    po_max: float,
    k_si_mm: float,
    hill_h: float,
    gamma_ps: float,
    e_na_mv: float,
    v_mv: float,
    na_o_mm: float,
) -> float:
    po = open_probability(na_o_mm, po_max, k_si_mm, hill_h)
    single_current_pa = gamma_ps * 1e-3 * (v_mv - e_na_mv)
    return n_channels * (single_current_pa ** 2) * po * (1.0 - po)


def main() -> None:
    # Reference biophysical model: high surface density, low resting Po (uncleaved ENaC)
    true_params = {
        "n_channels": 1000.0,
        "po_max": 0.20,
        "k_si_mm": 30.0,
        "hill_h": 1.4,
        "gamma_ps": 5.0,
        "e_na_mv": 60.0,
        "renal_gain": 1.0,
    }

    # Mechanistically incompatible model: 4x fewer channels, 4x higher Po_max (constitutively active)
    fake_params = {
        "n_channels": 250.0,
        "po_max": 0.80,
        "k_si_mm": 30.0,
        "hill_h": 1.4,
        "gamma_ps": 5.0,
        "e_na_mv": 60.0,
        "renal_gain": 1.0,
    }

    voltages_mv = [-120.0, -100.0, -80.0, -60.0, -40.0, -20.0, 0.0, 20.0, 40.0]
    na_concs_mm = [5.0, 15.0, 30.0, 60.0, 110.0, 140.0]

    sq_errors = []
    true_currents = []
    for v_mv in voltages_mv:
        for na_mm in na_concs_mm:
            i_true = macro_current_pa(
                true_params["n_channels"],
                true_params["po_max"],
                true_params["k_si_mm"],
                true_params["hill_h"],
                true_params["gamma_ps"],
                true_params["e_na_mv"],
                v_mv,
                na_mm,
            )
            i_fake = macro_current_pa(
                fake_params["n_channels"],
                fake_params["po_max"],
                fake_params["k_si_mm"],
                fake_params["hill_h"],
                fake_params["gamma_ps"],
                fake_params["e_na_mv"],
                v_mv,
                na_mm,
            )
            sq_errors.append((i_true - i_fake) ** 2)
            true_currents.append(i_true)

    rmse_macro_pa = math.sqrt(sum(sq_errors) / len(sq_errors))

    # Organismal steady-state Na+ balance proxy at V=-80 mV, [Na+]_o=110 mM
    i_ref_true = macro_current_pa(
        true_params["n_channels"], true_params["po_max"], true_params["k_si_mm"],
        true_params["hill_h"], true_params["gamma_ps"], true_params["e_na_mv"], -80.0, 110.0,
    )
    i_ref_fake = macro_current_pa(
        fake_params["n_channels"], fake_params["po_max"], fake_params["k_si_mm"],
        fake_params["hill_h"], fake_params["gamma_ps"], fake_params["e_na_mv"], -80.0, 110.0,
    )
    renal_flux_diff = abs(true_params["renal_gain"] * i_ref_true - fake_params["renal_gain"] * i_ref_fake)

    # Orthogonal tests omitted by LIFE-20210 spec: (1) noise analysis, (2) proteolytic cleavage
    test_v = -80.0
    test_na = 15.0

    i_true_test = abs(macro_current_pa(
        true_params["n_channels"], true_params["po_max"], true_params["k_si_mm"],
        true_params["hill_h"], true_params["gamma_ps"], true_params["e_na_mv"], test_v, test_na,
    ))
    i_fake_test = abs(macro_current_pa(
        fake_params["n_channels"], fake_params["po_max"], fake_params["k_si_mm"],
        fake_params["hill_h"], fake_params["gamma_ps"], fake_params["e_na_mv"], test_v, test_na,
    ))

    var_true = current_variance_pa2(
        true_params["n_channels"], true_params["po_max"], true_params["k_si_mm"],
        true_params["hill_h"], true_params["gamma_ps"], true_params["e_na_mv"], test_v, test_na,
    )
    var_fake = current_variance_pa2(
        fake_params["n_channels"], fake_params["po_max"], fake_params["k_si_mm"],
        fake_params["hill_h"], fake_params["gamma_ps"], fake_params["e_na_mv"], test_v, test_na,
    )

    vmr_true_pa = var_true / i_true_test
    vmr_fake_pa = var_fake / i_fake_test

    # Trypsin cleavage pushes Po_max toward 0.90 at constant surface density N
    po_cleaved = 0.90
    i_post_true = abs(macro_current_pa(
        true_params["n_channels"], po_cleaved, true_params["k_si_mm"],
        true_params["hill_h"], true_params["gamma_ps"], true_params["e_na_mv"], test_v, test_na,
    ))
    i_post_fake = abs(macro_current_pa(
        fake_params["n_channels"], po_cleaved, fake_params["k_si_mm"],
        fake_params["hill_h"], fake_params["gamma_ps"], fake_params["e_na_mv"], test_v, test_na,
    ))
    trypsin_fold_true = i_post_true / i_true_test
    trypsin_fold_fake = i_post_fake / i_fake_test

    report = {
        "problem_id": "LIFE-20210",
        "n_conditions_screened": len(sq_errors),
        "macroscopic_iv_and_na_si_rmse_pa": rmse_macro_pa,
        "renal_steady_state_flux_diff_pa": renal_flux_diff,
        "parameter_n_error_pct": 100.0 * abs(fake_params["n_channels"] - true_params["n_channels"]) / true_params["n_channels"],
        "parameter_po_max_error_pct": 100.0 * abs(fake_params["po_max"] - true_params["po_max"]) / true_params["po_max"],
        "missing_discriminator_1_noise_vmr_true_pa": round(vmr_true_pa, 6),
        "missing_discriminator_1_noise_vmr_fake_pa": round(vmr_fake_pa, 6),
        "missing_discriminator_2_trypsin_fold_true": round(trypsin_fold_true, 6),
        "missing_discriminator_2_trypsin_fold_fake": round(trypsin_fold_fake, 6),
    }

    assert rmse_macro_pa < 1e-12
    assert renal_flux_diff < 1e-12
    assert abs(trypsin_fold_true - trypsin_fold_fake) > 3.0
    assert vmr_true_pa / vmr_fake_pa > 2.0

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
