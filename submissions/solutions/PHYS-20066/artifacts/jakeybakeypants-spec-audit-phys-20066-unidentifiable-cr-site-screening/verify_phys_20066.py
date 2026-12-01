import math
import statistics


def arrhenius_rate(prefactor: float, ea_j_mol: float, temp_k: float) -> float:
    r_gas = 8.314462618
    return prefactor * math.exp(-ea_j_mol / (r_gas * temp_k))


def fit_single_site_arrhenius(temps: list[float], rates: list[float]) -> tuple[float, float, float, float]:
    r_gas = 8.314462618
    xs = [1.0 / t for t in temps]
    ys = [math.log(r) for r in rates]
    x_mean = statistics.mean(xs)
    y_mean = statistics.mean(ys)
    num = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
    den = sum((x - x_mean) ** 2 for x in xs)
    slope = num / den
    intercept = y_mean - slope * x_mean
    ea_fit = -slope * r_gas
    a_fit = math.exp(intercept)
    preds = [arrhenius_rate(a_fit, ea_fit, t) for t in temps]
    rel_errors = [abs(p - r) / r for p, r in zip(preds, rates)]
    rel_rmse = math.sqrt(sum(e * e for e in rel_errors) / len(rel_errors))
    max_rel_err = max(rel_errors)
    return a_fit, ea_fit, rel_rmse, max_rel_err


def main() -> None:
    temps = [320.0 + 5.0 * i for i in range(13)]

    a_true = 1.2e6
    ea_true = 45000.0
    bulk_true = [arrhenius_rate(a_true, ea_true, t) for t in temps]

    print("=== Loophole 1: Active-Fraction & Spectator-Cr Degeneracy ===")
    for f_active in (1.0, 0.25, 0.05, 0.01):
        a_rescaled = a_true / f_active
        bulk_pred = [f_active * arrhenius_rate(a_rescaled, ea_true, t) for t in temps]
        max_diff = max(abs(p - r) for p, r in zip(bulk_pred, bulk_true))
        tof_350 = arrhenius_rate(a_rescaled, ea_true, 350.0)
        print(
            f"f_active={f_active:.2f} (spectator={1.0 - f_active:.2f}) | "
            f"TOF(350K)={tof_350:.4f} s^-1 | max_bulk_rate_error={max_diff:.2e} s^-1"
        )

    f_a, a_a, ea_a = 0.40, 5.0e4, 36000.0
    f_b, a_b, ea_b = 0.60, 1.5e7, 52000.0
    rates_2site = [
        f_a * arrhenius_rate(a_a, ea_a, t) + f_b * arrhenius_rate(a_b, ea_b, t)
        for t in temps
    ]

    a_fit, ea_fit, rel_rmse, max_rel_err = fit_single_site_arrhenius(temps, rates_2site)

    r_a_350 = f_a * arrhenius_rate(a_a, ea_a, 350.0)
    r_b_350 = f_b * arrhenius_rate(a_b, ea_b, 350.0)
    w_a = r_a_350 / (r_a_350 + r_b_350)
    w_b = 1.0 - w_a
    mn_ratio = 5.0
    dispersity_single = 2.0
    dispersity_2site = 2.0 * (1.0 + w_a * w_b * (mn_ratio + 1.0 / mn_ratio - 2.0))

    print("\n=== Loophole 2: Multi-Site Mixture Mimics Single-Site Bulk Kinetics ===")
    print(f"2-site true params: E_a1={ea_a/1000:.1f} kJ/mol, E_a2={ea_b/1000:.1f} kJ/mol")
    print(f"Apparent 1-site fit: A_app={a_fit:.3e} s^-1, E_a_app={ea_fit/1000:.2f} kJ/mol")
    print(f"Bulk rate fit Rel-RMSE={rel_rmse*100:.3f}%, Max-Rel-Err={max_rel_err*100:.3f}%")
    print(
        f"Site-resolved polymer dispersity (Mw/Mn): single-site={dispersity_single:.2f} "
        f"vs 2-site={dispersity_2site:.2f} (+{(dispersity_2site/dispersity_single - 1.0)*100:.1f}%)"
    )

    assert rel_rmse < 0.01, "Expected <1% bulk kinetic residual for 2-site mixture"
    assert dispersity_2site > 3.0, "Expected non-single-site polymer dispersity (>3.0)"
    print("\nVERDICT: PHYS-20066 admits non-identifiable multi-site & spectator-Cr models under unformalized bulk screening.")


if __name__ == "__main__":
    main()
