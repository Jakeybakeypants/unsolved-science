import math


def kinetic_resolution_demo():
    # Racemic substrate R0 = S0 = 0.5 undergoing selective depletion (k_s > k_r)
    r0, s0 = 0.5, 0.5
    k_r, k_s = 1.5, 3.0
    t = 4.0
    r_t = r0 * math.exp(-k_r * t)
    s_t = s0 * math.exp(-k_s * t)
    yield_total = r_t + s_t
    ee = (r_t - s_t) / yield_total
    effective_asymmetric_yield = yield_total * ee
    return yield_total, ee, effective_asymmetric_yield


def rk4_step(state, dt, k0, ka, ki):
    def deriv(a, r, s):
        da = -(2.0 * k0 + ka * (r + s)) * a
        dr = (k0 + ka * r) * a - ki * r * s
        ds = (k0 + ka * s) * a - ki * r * s
        return da, dr, ds

    a, r, s = state
    k1 = deriv(a, r, s)
    k2 = deriv(a + 0.5 * dt * k1[0], r + 0.5 * dt * k1[1], s + 0.5 * dt * k1[2])
    k3 = deriv(a + 0.5 * dt * k2[0], r + 0.5 * dt * k2[1], s + 0.5 * dt * k2[2])
    k4 = deriv(a + dt * k3[0], r + dt * k3[1], s + dt * k3[2])
    return (
        a + (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0]),
        r + (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1]),
        s + (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2]),
    )


def frank_autocatalysis_demo(ee_seed=1e-4, target_ee=0.80, max_t=40.0):
    k0, ka, ki = 0.001, 1.0, 100.0
    dt = 0.005
    c0 = 0.01
    state = (1.0, c0 * (1.0 + ee_seed) / 2.0, c0 * (1.0 - ee_seed) / 2.0)
    t_match = None
    ee_at_match = None
    t = 0.0
    steps = int(max_t / dt)
    for _ in range(steps):
        state = rk4_step(state, dt, k0, ka, ki)
        t += dt
        _, r, s = state
        ee = (r - s) / (r + s)
        if t_match is None and ee >= target_ee:
            t_match = t
            ee_at_match = ee
    _, r_end, s_end = state
    ee_final = (r_end - s_end) / (r_end + s_end)
    amplification_ratio = ee_final / ee_seed
    return t_match, ee_at_match, ee_final, amplification_ratio


def horeau_metric_conflation_demo(true_ee=0.50, beta=-0.6):
    # Horeau nonlinear effect: optical rotation ratio diverges from true ee
    apparent_ee_from_alpha = true_ee * (1.0 - beta * (1.0 - true_ee * true_ee))
    rel_error = abs(apparent_ee_from_alpha - true_ee) / true_ee
    return true_ee, apparent_ee_from_alpha, rel_error


def main():
    print("=== PHYS-21208 Spec Audit Verification ===")

    # 1A. Yield-unconstrained ee metric gaming
    y_tot, ee_kr, eff_y = kinetic_resolution_demo()
    print(
        f"[Loophole 1A] Yield-unconstrained ee gaming: "
        f"ee = {ee_kr * 100:.2f}%, total yield = {y_tot * 100:.4f}%, "
        f"effective chiral yield = {eff_y * 100:.4f}%"
    )
    assert ee_kr > 0.99 and y_tot < 0.005

    # 1B. Divergent chiral amplification ratio T = ee_prod / ee_seed
    ee_seed = 1e-4
    t_match, ee_match, ee_final, amp_ratio = frank_autocatalysis_demo(
        ee_seed=ee_seed, target_ee=0.80, max_t=40.0
    )
    print(
        f"[Loophole 1B] Frank autocatalysis from racemic-level fluctuation "
        f"(ee_seed={ee_seed:.1e}): final ee = {ee_final * 100:.2f}%, "
        f"amplification ratio T = {amp_ratio:.1f}x"
    )
    assert t_match is not None and ee_final > 0.95 and amp_ratio > 9000.0

    # 2. Single-endpoint screening non-identifiability (Model A vs Model B)
    k_r_a, k_s_a = 0.9, 0.1
    ee_model_a = (k_r_a - k_s_a) / (k_r_a + k_s_a)
    print(
        f"[Loophole 2] Single-endpoint non-identifiability at t*={t_match:.3f}: "
        f"Model A (genuine catalysis, ee_cat=1.0) gives ee={ee_model_a:.4f}; "
        f"Model B (achiral + Frank amplification of ee_seed=1e-4) gives ee={ee_match:.4f}"
    )
    assert abs(ee_model_a - ee_match) < 0.01

    # 3. Observable conflation (optical rotation vs true ee under Horeau effect)
    true_ee, app_ee, rel_err = horeau_metric_conflation_demo(true_ee=0.50, beta=-0.6)
    print(
        f"[Loophole 3] Observable conflation (Horeau effect): "
        f"true ee = {true_ee:.2f}, apparent ee from [alpha] = {app_ee:.4f} "
        f"(relative inflation = {rel_err * 100:.1f}%)"
    )
    assert rel_err > 0.40

    print("ALL SPEC LOOPHOLE PROOFS VERIFIED.")


if __name__ == "__main__":
    main()
