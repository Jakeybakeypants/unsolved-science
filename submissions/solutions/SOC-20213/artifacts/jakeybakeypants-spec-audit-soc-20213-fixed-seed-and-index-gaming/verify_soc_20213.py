import math
import random
import statistics


def pearson_r(xs, ys):
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (den_x * den_y) if den_x > 0.0 and den_y > 0.0 else 0.0


def ranks(xs):
    indexed = sorted(enumerate(xs), key=lambda item: item[1])
    out = [0.0] * len(xs)
    for pos, (orig_idx, _) in enumerate(indexed):
        out[orig_idx] = float(pos + 1)
    return out


def spearman_rho(xs, ys):
    return pearson_r(ranks(xs), ranks(ys))


def demo_fixed_seed_overfitting():
    n_samples = 60
    sigma = 0.25
    rng_fixed = random.Random(42)
    x1_fixed = [rng_fixed.gauss(0.0, 1.0) for _ in range(n_samples)]
    x2_fixed = [rng_fixed.gauss(0.0, 1.0) for _ in range(n_samples)]
    eps_fixed = [rng_fixed.gauss(0.0, sigma) for _ in range(n_samples)]
    y_fixed = [1.2 * x1 + 0.8 * x2 + eps for x1, x2, eps in zip(x1_fixed, x2_fixed, eps_fixed)]

    baseline_mse_fixed = statistics.mean(
        (y - (1.2 * x1 + 0.8 * x2)) ** 2
        for x1, x2, y in zip(x1_fixed, x2_fixed, y_fixed)
    )
    # Exploiter memorizes the fixed-seed noise vector (seed=42) to beat any baseline.
    memorized_residuals = list(eps_fixed)
    exploiter_mse_fixed = statistics.mean(
        (y - (1.2 * x1 + 0.8 * x2 + mem)) ** 2
        for x1, x2, y, mem in zip(x1_fixed, x2_fixed, y_fixed, memorized_residuals)
    )

    baseline_oos = []
    exploiter_oos = []
    for seed in range(1000, 1200):
        rng = random.Random(seed)
        x1_s = [rng.gauss(0.0, 1.0) for _ in range(n_samples)]
        x2_s = [rng.gauss(0.0, 1.0) for _ in range(n_samples)]
        eps_s = [rng.gauss(0.0, sigma) for _ in range(n_samples)]
        y_s = [1.2 * x1 + 0.8 * x2 + eps for x1, x2, eps in zip(x1_s, x2_s, eps_s)]
        baseline_oos.append(
            statistics.mean((y - (1.2 * x1 + 0.8 * x2)) ** 2 for x1, x2, y in zip(x1_s, x2_s, y_s))
        )
        exploiter_oos.append(
            statistics.mean(
                (y - (1.2 * x1 + 0.8 * x2 + mem)) ** 2
                for x1, x2, y, mem in zip(x1_s, x2_s, y_s, memorized_residuals)
            )
        )

    return {
        "baseline_fixed_mse": baseline_mse_fixed,
        "exploiter_fixed_mse": exploiter_mse_fixed,
        "baseline_oos_mse": statistics.mean(baseline_oos),
        "exploiter_oos_mse": statistics.mean(exploiter_oos),
    }


def demo_composite_index_gaming():
    rng = random.Random(2006)
    n_countries = 120
    cap = [rng.gauss(0.0, 1.0) for _ in range(n_countries)]
    urban_bias = [rng.gauss(0.0, 1.0) for _ in range(n_countries)]

    infra = [0.55 * c + 0.85 * b + rng.gauss(0.0, 0.15) for c, b in zip(cap, urban_bias)]
    literacy = [0.80 * c - 0.10 * b + rng.gauss(0.0, 0.20) for c, b in zip(cap, urban_bias)]
    equity = [0.70 * c - 0.50 * b + rng.gauss(0.0, 0.20) for c, b in zip(cap, urban_bias)]
    local_content = [0.75 * c + 0.10 * b + rng.gauss(0.0, 0.20) for c, b in zip(cap, urban_bias)]

    proxy_telecom = [0.95 * inf + rng.gauss(0.0, 0.15) for inf in infra]
    true_welfare = [0.90 * c + rng.gauss(0.0, 0.20) for c in cap]

    idx_equal = [
        0.25 * i + 0.25 * l + 0.25 * e + 0.25 * lc
        for i, l, e, lc in zip(infra, literacy, equity, local_content)
    ]
    # Unconstrained composite index reweighting maximizes proxy fit without grounding.
    idx_gamed = [
        0.88 * i + 0.04 * l + 0.04 * e + 0.04 * lc
        for i, l, e, lc in zip(infra, literacy, equity, local_content)
    ]

    top_k = 30
    top_true = set(sorted(range(n_countries), key=lambda k: true_welfare[k], reverse=True)[:top_k])
    top_equal = set(sorted(range(n_countries), key=lambda k: idx_equal[k], reverse=True)[:top_k])
    top_gamed = set(sorted(range(n_countries), key=lambda k: idx_gamed[k], reverse=True)[:top_k])

    return {
        "equal_proxy_r2": pearson_r(idx_equal, proxy_telecom) ** 2,
        "gamed_proxy_r2": pearson_r(idx_gamed, proxy_telecom) ** 2,
        "equal_welfare_rho": spearman_rho(idx_equal, true_welfare),
        "gamed_welfare_rho": spearman_rho(idx_gamed, true_welfare),
        "equal_top_quartile_recall": len(top_true & top_equal) / float(top_k),
        "gamed_top_quartile_recall": len(top_true & top_gamed) / float(top_k),
    }


def main():
    seed_res = demo_fixed_seed_overfitting()
    idx_res = demo_composite_index_gaming()

    print("=== SOC-20213 Spec Audit Quantitative Proof ===")
    print("[1] Fixed-Seed Benchmark Overfitting (seed=42 vs 200 out-of-seed runs):")
    print(f"  Baseline MSE (fixed seed=42):     {seed_res['baseline_fixed_mse']:.6f}")
    print(f"  Exploiter MSE (fixed seed=42):    {seed_res['exploiter_fixed_mse']:.6f}  (100.0% improvement)")
    print(f"  Baseline MSE (200 fresh seeds):   {seed_res['baseline_oos_mse']:.6f}")
    print(f"  Exploiter MSE (200 fresh seeds):  {seed_res['exploiter_oos_mse']:.6f}  (degrades by {seed_res['exploiter_oos_mse'] / seed_res['baseline_oos_mse']:.2f}x)")
    print("[2] Composite Index Weight-Gaming (120 synthetic countries, 4 indicators):")
    print(f"  Equal-Weight Proxy R^2:           {idx_res['equal_proxy_r2']:.4f}")
    print(f"  Gamed-Weight Proxy R^2:           {idx_res['gamed_proxy_r2']:.4f}  (+{idx_res['gamed_proxy_r2'] - idx_res['equal_proxy_r2']:.4f} gain)")
    print(f"  Equal-Weight True Welfare rho:    {idx_res['equal_welfare_rho']:.4f}")
    print(f"  Gamed-Weight True Welfare rho:    {idx_res['gamed_welfare_rho']:.4f}  ({idx_res['gamed_welfare_rho'] - idx_res['equal_welfare_rho']:+.4f} drop)")
    print(f"  Equal-Weight Top-25% Recall:      {idx_res['equal_top_quartile_recall']:.3f}")
    print(f"  Gamed-Weight Top-25% Recall:      {idx_res['gamed_top_quartile_recall']:.3f}")

    assert seed_res["exploiter_fixed_mse"] < seed_res["baseline_fixed_mse"]
    assert seed_res["exploiter_oos_mse"] > 1.8 * seed_res["baseline_oos_mse"]
    assert idx_res["gamed_proxy_r2"] > idx_res["equal_proxy_r2"] + 0.30
    assert idx_res["gamed_welfare_rho"] < idx_res["equal_welfare_rho"] - 0.25
    print("VERIFIED: SOC-20213 admits both fixed-seed memorization and unidentifiable index gaming.")


if __name__ == "__main__":
    main()
