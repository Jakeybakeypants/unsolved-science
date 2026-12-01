import math
import random
import statistics


def generate_episode(seed: int, n_actions: int = 200) -> list[tuple[float, float, float]]:
    rng = random.Random(seed)
    items = []
    for _ in range(n_actions):
        val = rng.gauss(0.0, 1.0)
        complexity = rng.uniform(0.2, 1.5)
        u_err = rng.random()
        items.append((val, complexity, u_err))
    return items


def evaluate_policy(
    items: list[tuple[float, float, float]],
    taus: list[float],
    error_weight: float,
) -> tuple[float, float, float]:
    proc_costs = []
    err_costs = []
    totals = []
    for (val, complexity, u_err), tau in zip(items, taus):
        proc = tau * complexity
        p_err = 0.5 * math.exp(-2.5 * tau / complexity)
        is_err = 1.0 if u_err < p_err else 0.0
        err = is_err * abs(val)
        proc_costs.append(proc)
        err_costs.append(err)
        totals.append(proc + error_weight * err)
    return (
        statistics.fmean(proc_costs),
        statistics.fmean(err_costs),
        statistics.fmean(totals),
    )


def main() -> None:
    n_actions = 200
    true_weight = 2.0
    baseline_taus = [0.4] * n_actions

    fixed_seed_items = generate_episode(seed=42, n_actions=n_actions)
    _, _, base_fixed_total = evaluate_policy(fixed_seed_items, baseline_taus, true_weight)

    overfit_taus = []
    for val, complexity, u_err in fixed_seed_items:
        p0 = 0.5
        c0 = 0.0 + true_weight * (abs(val) if u_err < p0 else 0.0)
        p1 = 0.5 * math.exp(-2.5 / complexity)
        c1 = complexity + true_weight * (abs(val) if u_err < p1 else 0.0)
        overfit_taus.append(0.0 if c0 <= c1 else 1.0)

    _, _, overfit_fixed_total = evaluate_policy(fixed_seed_items, overfit_taus, true_weight)

    oos_base_totals = []
    oos_overfit_totals = []
    for s in range(1000, 1500):
        ep = generate_episode(seed=s, n_actions=n_actions)
        _, _, b_tot = evaluate_policy(ep, baseline_taus, true_weight)
        _, _, o_tot = evaluate_policy(ep, overfit_taus, true_weight)
        oos_base_totals.append(b_tot)
        oos_overfit_totals.append(o_tot)

    mean_oos_base = statistics.fmean(oos_base_totals)
    mean_oos_overfit = statistics.fmean(oos_overfit_totals)

    zero_taus = [0.0] * n_actions
    max_taus = [1.0] * n_actions
    b_proc, b_err, _ = evaluate_policy(fixed_seed_items, baseline_taus, true_weight)
    z_proc, z_err, _ = evaluate_policy(fixed_seed_items, zero_taus, true_weight)
    m_proc, m_err, _ = evaluate_policy(fixed_seed_items, max_taus, true_weight)

    fixed_gain_pct = 100.0 * (base_fixed_total - overfit_fixed_total) / base_fixed_total
    oos_degradation_pct = 100.0 * (mean_oos_overfit - mean_oos_base) / mean_oos_base

    print("SOC-20770 Spec Audit Repro (Political Economy Executive Procedure Costs)")
    print(f"[1] Fixed-seed overfitting (seed=42, weight={true_weight}):")
    print(f"    Baseline total cost (seed=42)       : {base_fixed_total:.4f}")
    print(f"    Memorized policy cost (seed=42)     : {overfit_fixed_total:.4f} ({fixed_gain_pct:.1f}% lower -> PASSES fixed-seed criteria)")
    print(f"    Baseline mean cost (500 fresh seeds): {mean_oos_base:.4f}")
    print(f"    Memorized mean cost (500 fresh seeds): {mean_oos_overfit:.4f} ({oos_degradation_pct:.1f}% WORSE out-of-sample)")
    print("[2] Unspecified cost-metric / weight gaming (seed=42):")
    print(f"    Baseline (tau=0.4): proc_cost={b_proc:.4f}, err_cost={b_err:.4f}")
    print(f"    Zero-review (tau=0.0): proc_cost={z_proc:.4f} (-100.0% delay), err_cost={z_err:.4f} (+{100.0*(z_err-b_err)/b_err:.1f}% error)")
    print(f"    Max-review (tau=1.0): proc_cost={m_proc:.4f} (+{100.0*(m_proc-b_proc)/b_proc:.1f}% delay), err_cost={m_err:.4f} ({100.0*(m_err-b_err)/b_err:.1f}% error)")

    assert overfit_fixed_total < base_fixed_total
    assert mean_oos_overfit > mean_oos_base
    assert z_proc < b_proc and z_err > b_err
    assert m_err < b_err and m_proc > b_proc


if __name__ == "__main__":
    main()
