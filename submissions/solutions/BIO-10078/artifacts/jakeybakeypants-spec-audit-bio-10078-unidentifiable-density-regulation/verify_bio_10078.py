import math
import random
import statistics


def ols_slope_and_t(xs, ys):
    n = len(xs)
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx
    intercept = my - slope * mx
    rss = sum((y - (intercept + slope * x)) ** 2 for x, y in zip(xs, ys))
    se_slope = math.sqrt((rss / (n - 2)) / sxx)
    t_stat = slope / se_slope
    return slope, t_stat


def run_spurious_density_dependence_audit():
    rng = random.Random(42)
    num_trials = 200
    t_len = 80
    sigma_proc = 0.05
    sigma_obs = 0.25
    false_positives = 0
    slopes = []
    t_stats = []
    for _ in range(num_trials):
        x = math.log(100.0)
        xs_true = [x]
        for _ in range(t_len):
            x = x + rng.gauss(0.0, sigma_proc)
            xs_true.append(x)
        ys_obs = [xt + rng.gauss(0.0, sigma_obs) for xt in xs_true]
        g_obs = [ys_obs[i + 1] - ys_obs[i] for i in range(t_len)]
        y_curr = ys_obs[:-1]
        slope, t_val = ols_slope_and_t(y_curr, g_obs)
        slopes.append(slope)
        t_stats.append(t_val)
        if slope < 0.0 and t_val < -2.0:
            false_positives += 1
    return {
        "trials": num_trials,
        "false_positives": false_positives,
        "false_positive_rate": false_positives / num_trials,
        "mean_estimated_slope": statistics.mean(slopes),
        "mean_t_stat": statistics.mean(t_stats),
    }


def run_mechanism_non_identifiability_audit():
    rng = random.Random(123)
    # Model A: 90% density-independent mortality (d0=1.8 vs r0=2.0), crowding alpha=0.002
    # Model B: 0% density-independent mortality (d0=0.0 vs r0=0.2), crowding alpha=0.002
    r0_a, d0_a, alpha_a = 2.0, 1.8, 0.002
    r0_b, d0_b, alpha_b = 0.2, 0.0, 0.002
    n_a, n_b = 40.0, 40.0
    traj_a = []
    traj_b = []
    max_abs_diff = 0.0
    for _ in range(100):
        eps = rng.gauss(0.0, 0.1)
        n_a = n_a * math.exp(r0_a - d0_a - alpha_a * n_a + eps)
        n_b = n_b * math.exp(r0_b - d0_b - alpha_b * n_b + eps)
        traj_a.append(n_a)
        traj_b.append(n_b)
        diff = abs(n_a - n_b)
        if diff > max_abs_diff:
            max_abs_diff = diff
    return {
        "eq_density_model_a": (r0_a - d0_a) / alpha_a,
        "eq_density_model_b": (r0_b - d0_b) / alpha_b,
        "mean_density_a": statistics.mean(traj_a),
        "mean_density_b": statistics.mean(traj_b),
        "max_trajectory_diff": max_abs_diff,
    }


def main():
    spurious = run_spurious_density_dependence_audit()
    non_id = run_mechanism_non_identifiability_audit()
    print("=== BIO-10078 Spec Audit Quantitative Repro ===")
    print("[1] Spurious density dependence from observation noise on a 100% density-independent walk:")
    print(f"    True density-dependence slope: 0.0000")
    print(f"    Mean OLS estimated slope:      {spurious['mean_estimated_slope']:.4f}")
    print(f"    Mean t-statistic:              {spurious['mean_t_stat']:.2f}")
    print(
        f"    False-positive rate (t < -2):  {spurious['false_positives']}/{spurious['trials']} "
        f"({100.0 * spurious['false_positive_rate']:.1f}%)"
    )
    print("[2] Observational non-identifiability between density-independent and intrinsic rates:")
    print(
        f"    Equilibrium N* (Model A, d0=1.8): {non_id['eq_density_model_a']:.2f} | "
        f"(Model B, d0=0.0): {non_id['eq_density_model_b']:.2f}"
    )
    print(
        f"    100-step mean density:            A={non_id['mean_density_a']:.4f}, "
        f"B={non_id['mean_density_b']:.4f}"
    )
    print(f"    Max trajectory divergence |A-B|:  {non_id['max_trajectory_diff']:.3e}")
    assert spurious["false_positive_rate"] > 0.90
    assert non_id["max_trajectory_diff"] < 1e-12


if __name__ == "__main__":
    main()
