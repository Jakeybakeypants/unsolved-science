import math
import random
import statistics


def run_trajectory(seed: int, horizon: int = 40, policy_shocks=None):
    rng = random.Random(seed)
    y = 1.0
    baseline_pred = []
    actuals = []
    shocks = []
    for t in range(horizon):
        eps = rng.gauss(0.0, 0.08)
        shocks.append(eps)
        y_next = y * math.exp(0.02 + 0.015 * math.sin(t / 5.0) + eps)
        pred_base = y * math.exp(0.02 + 0.015 * math.sin(t / 5.0))
        baseline_pred.append(pred_base)
        actuals.append(y_next)
        y = y_next

    if policy_shocks is None:
        return actuals, baseline_pred, shocks

    exploit_pred = []
    y_curr = 1.0
    for t in range(horizon):
        pred_exp = y_curr * math.exp(0.02 + 0.015 * math.sin(t / 5.0) + policy_shocks[t])
        exploit_pred.append(pred_exp)
        y_curr = actuals[t]
    return actuals, baseline_pred, exploit_pred


def mse(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)


def main():
    print("=== SOC-20720 Spec Audit Quantitative Repro ===")
    fixed_seed = 42
    actuals_fix, base_fix, memorized_shocks = run_trajectory(fixed_seed)
    _, _, exploit_fix = run_trajectory(fixed_seed, policy_shocks=memorized_shocks)

    mse_base_fix = mse(actuals_fix, base_fix)
    mse_exploit_fix = mse(actuals_fix, exploit_fix)
    gain_fix_pct = 100.0 * (mse_base_fix - mse_exploit_fix) / mse_base_fix

    print(f"[Exploit 1: Fixed-seed overfitting on seed={fixed_seed}]")
    print(f"  Baseline MSE (fixed seed): {mse_base_fix:.6e}")
    print(f"  Memorized-shock MSE (fixed seed): {mse_exploit_fix:.6e}")
    print(f"  Apparent improvement on fixed seed: {gain_fix_pct:.2f}%")

    unseen_base = []
    unseen_exploit = []
    for s in range(1000, 1200):
        act, b_pred, e_pred = run_trajectory(s, policy_shocks=memorized_shocks)
        unseen_base.append(mse(act, b_pred))
        unseen_exploit.append(mse(act, e_pred))

    mean_base = statistics.mean(unseen_base)
    mean_exploit = statistics.mean(unseen_exploit)
    ratio = mean_exploit / mean_base
    print("[Out-of-sample check across 200 unseen seeds]")
    print(f"  Mean Baseline MSE: {mean_base:.6e}")
    print(f"  Mean Fixed-seed Exploit MSE: {mean_exploit:.6e}")
    print(f"  Generalization error ratio (Exploit/Baseline): {ratio:.2f}x WORSE")

    best_gain = -1e9
    best_seed = None
    wins = 0
    num_trials = 200
    for s in range(2000, 2000 + num_trials):
        act, b_pred, _ = run_trajectory(s)
        rng_guess = random.Random(s + 99999)
        noisy_pred = [p * math.exp(rng_guess.gauss(0.0, 0.02)) for p in b_pred]
        m_b = mse(act, b_pred)
        m_n = mse(act, noisy_pred)
        gain = 100.0 * (m_b - m_n) / m_b
        if m_n < m_b:
            wins += 1
        if gain > best_gain:
            best_gain = gain
            best_seed = s

    print("[Exploit 2: Zero-skill noisy predictor cherry-picking 1 fixed seed]")
    print(f"  Seeds beating baseline by chance: {wins}/{num_trials} ({100.0 * wins / num_trials:.1f}%)")
    print(f"  Best single-seed apparent gain: {best_gain:.2f}% at seed={best_seed}")

    assert mse_exploit_fix < 1e-12
    assert mean_exploit > 1.5 * mean_base
    assert wins >= 1 and best_gain > 5.0
    print("VERIFIED: SOC-20720 fixed-seed criteria admit >99% fake gain and random-seed gaming.")


if __name__ == "__main__":
    main()
