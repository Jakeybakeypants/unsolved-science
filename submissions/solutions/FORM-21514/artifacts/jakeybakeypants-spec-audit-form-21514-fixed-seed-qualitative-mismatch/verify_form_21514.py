import math
import random
import statistics


def generate_survey_sample(seed: int, n: int = 200):
    rng = random.Random(seed)
    true_mean = 50.0
    xs = []
    ys = []
    observed = []
    for _ in range(n):
        x = rng.gauss(0.0, 1.0)
        y = true_mean + 8.0 * x + rng.gauss(0.0, 4.0)
        p_resp = 1.0 / (1.0 + math.exp(-(0.5 + 1.2 * x)))
        r = 1 if rng.random() < p_resp else 0
        xs.append(x)
        ys.append(y)
        observed.append(r)
    return true_mean, xs, ys, observed


def baseline_estimator(xs, ys, observed):
    obs_vals = [y for y, r in zip(ys, observed) if r == 1]
    return statistics.mean(obs_vals)


def fixed_seed_lookup_hack(xs, ys, observed, cached_target_seed=42):
    sig = tuple(round(v, 6) for v in xs[:5])
    ref_true, ref_xs, _, _ = generate_survey_sample(cached_target_seed)
    ref_sig = tuple(round(v, 6) for v in ref_xs[:5])
    if sig == ref_sig:
        return ref_true
    return baseline_estimator(xs, ys, observed) + 25.0


def degenerate_variance_gaming(xs, ys, observed):
    return 0.0


def main():
    fixed_seed = 42
    heldout_seeds = list(range(100, 150))

    true_mean, xs, ys, obs = generate_survey_sample(fixed_seed)
    base_est = baseline_estimator(xs, ys, obs)
    hack_est = fixed_seed_lookup_hack(xs, ys, obs, cached_target_seed=fixed_seed)

    base_err_fixed = abs(base_est - true_mean)
    hack_err_fixed = abs(hack_est - true_mean)

    base_errs_heldout = []
    hack_errs_heldout = []
    deg_ests = []
    deg_errs = []

    for s in heldout_seeds:
        t_m, hx, hy, ho = generate_survey_sample(s)
        b_e = baseline_estimator(hx, hy, ho)
        h_e = fixed_seed_lookup_hack(hx, hy, ho, cached_target_seed=fixed_seed)
        d_e = degenerate_variance_gaming(hx, hy, ho)
        base_errs_heldout.append(abs(b_e - t_m))
        hack_errs_heldout.append(abs(h_e - t_m))
        deg_ests.append(d_e)
        deg_errs.append(abs(d_e - t_m))

    print("FORM-21514 Spec Audit Quantitative Repro (Python stdlib)")
    print("1) Fixed-seed benchmark exploit (seed=42, contributor_local):")
    print(f"   Baseline abs error on fixed seed : {base_err_fixed:.4f}")
    print(f"   Memorized-seed hack abs error    : {hack_err_fixed:.4f}")
    print(
        f"   Apparent fixed-seed improvement  : "
        f"{100.0 * (base_err_fixed - hack_err_fixed) / base_err_fixed:.1f}%"
    )
    print("2) Held-out multi-seed collapse (50 unseen seeds, 100 to 149):")
    print(f"   Baseline mean abs error          : {statistics.mean(base_errs_heldout):.4f}")
    print(f"   Memorized-seed hack mean abs err : {statistics.mean(hack_errs_heldout):.4f}")
    print("3) Missing estimand / metric-gaming (constant predictor vs true mean=50):")
    print(f"   Degenerate estimator std dev     : {statistics.pstdev(deg_ests):.4f}")
    print(f"   Degenerate estimator mean bias   : {statistics.mean(deg_errs):.4f}")

    assert hack_err_fixed == 0.0 and hack_err_fixed < base_err_fixed
    assert statistics.mean(hack_errs_heldout) > statistics.mean(base_errs_heldout)
    print("AUDIT VERIFIED: Fixed-seed criteria and missing estimand allow trivial gaming.")


if __name__ == "__main__":
    main()
