import math
import random
import statistics


def solve_closed_cycle_steady_state(k_ab, k_ba, k_bc, k_cb, k_ca, k_ac):
    """Exact steady state of 3-species reaction cycle A <-> B <-> C <-> A."""
    w_a = k_ba * k_ca + k_ba * k_cb + k_bc * k_ca
    w_b = k_ab * k_cb + k_ab * k_ca + k_ac * k_cb
    w_c = k_ac * k_bc + k_bc * k_ab + k_ac * k_ba
    total = w_a + w_b + w_c
    p_a, p_b, p_c = w_a / total, w_b / total, w_c / total
    gamma = (k_ab * k_bc * k_ca) / (k_ba * k_cb * k_ac)
    delta_g_cycle = -math.log(gamma)
    flux = k_ab * p_a - k_ba * p_b
    return p_a, p_b, p_c, gamma, delta_g_cycle, flux


def simulate_cycle_ode(k_ab, k_ba, k_bc, k_cb, k_ca, k_ac, steps=15000, dt=0.01):
    """Numerical ODE integration verifying exact steady-state solution."""
    a, b, c = 1.0, 0.0, 0.0
    for _ in range(steps):
        da = -(k_ab + k_ac) * a + k_ba * b + k_ca * c
        db = k_ab * a - (k_ba + k_bc) * b + k_cb * c
        dc = k_ac * a + k_bc * b - (k_ca + k_cb) * c
        a += dt * da
        b += dt * db
        c += dt * dc
    return a, b, c


def run_frank_gillespie(seed, max_steps=1000):
    """Stochastic mass-conserving Frank chiral symmetry-breaking model."""
    rng = random.Random(seed)
    a, l_count, d_count = 80, 10, 10
    k_a = 0.05
    k_i = 0.15
    k_0 = 0.005

    for _ in range(max_steps):
        r1 = k_a * a * l_count
        r2 = k_a * a * d_count
        r3 = k_i * l_count * d_count
        r4 = k_0 * a
        r5 = k_0 * a
        total_r = r1 + r2 + r3 + r4 + r5
        if total_r <= 0.0:
            break
        u = rng.random() * total_r
        if u < r1:
            a -= 1
            l_count += 1
        elif u < r1 + r2:
            a -= 1
            d_count += 1
        elif u < r1 + r2 + r3:
            l_count -= 1
            d_count -= 1
            a += 2
        elif u < r1 + r2 + r3 + r4:
            a -= 1
            l_count += 1
        else:
            a -= 1
            d_count += 1

    denom = l_count + d_count
    ee_signed = (l_count - d_count) / denom if denom > 0 else 0.0
    return l_count, d_count, ee_signed


def main():
    print("=== PHYS-21209 Spec Audit Quantitative Proof ===")

    # 1. Thermodynamic / Wegscheider loophole in unconstrained simulation
    eq_params = (1.0, 1.0, 0.1, 1.0, 1.0, 0.1)
    p_a_eq, p_b_eq, p_c_eq, gamma_eq, dg_eq, flux_eq = solve_closed_cycle_steady_state(*eq_params)
    _, _, c_ode_eq = simulate_cycle_ode(*eq_params)

    hack_params = (1.0, 1.0, 10.0, 0.1, 0.1, 0.01)
    p_a_hk, p_b_hk, p_c_hk, gamma_hk, dg_hk, flux_hk = solve_closed_cycle_steady_state(*hack_params)
    _, _, c_ode_hk = simulate_cycle_ode(*hack_params)

    print("\n[Loophole 1] Unconstrained Closed-Cycle Kinetics (Missing Wegscheider Check)")
    print(f"Physical equilibrium baseline: [C]_eq = {p_c_eq:.4f} (ODE={c_ode_eq:.4f}), Gamma = {gamma_eq:.4f}, dG_cycle/RT = {dg_eq:.4f}, flux = {flux_eq:.6f}")
    print(f"Thermodynamic-violating hack:  [C]_ss = {p_c_hk:.4f} (ODE={c_ode_hk:.4f}), Gamma = {gamma_hk:.4f}, dG_cycle/RT = {dg_hk:.4f}, flux = {flux_hk:.6f}")
    print(f"Yield inflation factor = {p_c_hk / p_c_eq:.2f}x without any external energy input.")

    assert abs(p_c_eq - c_ode_eq) < 1e-4
    assert abs(p_c_hk - c_ode_hk) < 1e-4
    assert abs(flux_eq) < 1e-12
    assert p_c_hk > 10.0 * p_c_eq and abs(dg_hk) > 5.0

    # 2. Fixed-seed overfitting loophole on unmodified stochastic baseline
    seeds = list(range(200))
    results = []
    for s in seeds:
        l_c, d_c, ee = run_frank_gillespie(s)
        results.append((s, l_c, d_c, ee))

    ee_values = [r[3] for r in results]
    mean_ee = statistics.mean(ee_values)
    stdev_ee = statistics.stdev(ee_values)
    best_seed, best_l, best_d, best_ee = max(results, key=lambda r: r[3])
    worst_seed, worst_l, worst_d, worst_ee = min(results, key=lambda r: r[3])

    print("\n[Loophole 2] Fixed-Seed Selection on Unmodified Stochastic Baseline (N=200 seeds)")
    print(f"Ensemble signed ee across 200 seeds: mean = {mean_ee:+.4f}, stdev = {stdev_ee:.4f}")
    print(f"Cherry-picked fixed seed {best_seed}: L={best_l}, D={best_d}, signed ee = {best_ee:+.4f}")
    print(f"Unfavorable fixed seed   {worst_seed}: L={worst_l}, D={worst_d}, signed ee = {worst_ee:+.4f}")
    print(f"Fixed-seed apparent gain over ensemble mean (zero algorithmic change): {best_ee - mean_ee:+.4f}")

    assert best_ee > 0.90
    assert abs(mean_ee) < 0.30
    assert (best_ee - mean_ee) > 0.70

    print("\nALL QUANTITATIVE LOOPHOLE CHECKS PASSED.")


if __name__ == "__main__":
    main()
