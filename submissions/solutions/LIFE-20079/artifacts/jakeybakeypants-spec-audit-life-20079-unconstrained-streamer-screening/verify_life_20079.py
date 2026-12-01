import math
import statistics


def poiseuille_pressure_drop(mu, length, flow_rate, radius):
    return (8.0 * mu * length * flow_rate) / (math.pi * (radius ** 4))


def wall_shear_stress(mu, flow_rate, radius):
    return (4.0 * mu * flow_rate) / (math.pi * (radius ** 3))


def demonstrate_parameter_nonidentifiability():
    length = 1.0e-2
    flow_rate = 1.0e-10
    times = [float(t) for t in range(0, 101, 10)]

    mu_true = 1.0e-3
    r0_true = 25.0e-6

    scale = 2.0
    mu_fake = mu_true * (scale ** 4)
    r0_fake = r0_true * scale

    dp_diffs = []
    tau_ratios = []

    for t in times:
        clog_factor = 1.0 - 0.35 * (1.0 - math.exp(-t / 40.0))
        r_true = r0_true * clog_factor
        r_fake = r0_fake * clog_factor

        dp_true = poiseuille_pressure_drop(mu_true, length, flow_rate, r_true)
        dp_fake = poiseuille_pressure_drop(mu_fake, length, flow_rate, r_fake)
        rel_err = abs(dp_true - dp_fake) / dp_true
        dp_diffs.append(rel_err)

        tau_true = wall_shear_stress(mu_true, flow_rate, r_true)
        tau_fake = wall_shear_stress(mu_fake, flow_rate, r_fake)
        tau_ratios.append(tau_fake / tau_true)

    return max(dp_diffs), statistics.mean(tau_ratios)


def kv_extension(t, force_step, k_spring, eta_dashpot):
    tau = eta_dashpot / k_spring
    return (force_step / k_spring) * (1.0 - math.exp(-t / tau))


def purely_viscous_surrogate(t, slope_a, sat_b):
    return (slope_a * t) / (1.0 + (slope_a / sat_b) * t)


def demonstrate_constitutive_conflation():
    f0 = 1.0
    k_true = 0.05
    eta_true = 2.0
    tau_true = eta_true / k_true

    times_stage1 = [float(t) for t in range(0, 121, 5)]
    l_true_s1 = [kv_extension(t, f0, k_true, eta_true) for t in times_stage1]

    best_rmse = 1.0e9
    best_params = (0.0, 1.0)
    for ia in range(1, 200):
        a = 0.005 * ia
        for ib in range(10, 60):
            b = float(ib)
            preds = [purely_viscous_surrogate(t, a, b) for t in times_stage1]
            sq_err = [(p - y) ** 2 for p, y in zip(preds, l_true_s1)]
            rmse = math.sqrt(statistics.mean(sq_err))
            if rmse < best_rmse:
                best_rmse = rmse
                best_params = (a, b)

    mean_l = statistics.mean(l_true_s1)
    rel_rmse_s1 = best_rmse / mean_l

    l_kv_120 = l_true_s1[-1]
    a_best, b_best = best_params
    l_surr_120 = purely_viscous_surrogate(120.0, a_best, b_best)

    dt_check = 80.0
    l_kv_200 = l_kv_120 * math.exp(-dt_check / tau_true)
    l_surr_200 = l_surr_120
    recoil_err = abs(l_surr_200 - l_kv_200) / l_kv_200

    return rel_rmse_s1, l_kv_200, l_surr_200, recoil_err


def main():
    max_dp_rel_err, tau_ratio = demonstrate_parameter_nonidentifiability()
    rel_rmse_s1, l_kv_200, l_surr_200, recoil_err = demonstrate_constitutive_conflation()

    print("=== LIFE-20079 Spec Audit Quantitative Proof ===")
    print("1) Parameter Non-Identifiability (Poiseuille pressure-drop screening):")
    print(f"   Max relative error in dP(t) between (mu, r) and (16*mu, 2*r): {max_dp_rel_err:.3e}")
    print(f"   Resulting wall shear stress tau_w error factor: {tau_ratio:.2f}x (+{(tau_ratio - 1.0)*100:.1f}%)")
    print("2) Constitutive Model Conflation (single-flow screening vs flow-cessation recoil):")
    print(f"   Stage-1 constant-flow normalized RMSE (viscous surrogate vs Kelvin-Voigt): {rel_rmse_s1*100:.2f}%")
    print(f"   Post-cessation length at t=200s: true KV={l_kv_200:.2f} um, surrogate={l_surr_200:.2f} um")
    print(f"   Out-of-regime prediction error after flow cessation: {recoil_err*100:.1f}%")

    assert max_dp_rel_err < 1.0e-12
    assert tau_ratio >= 1.99
    assert rel_rmse_s1 < 0.05
    assert recoil_err > 4.0


if __name__ == "__main__":
    main()
