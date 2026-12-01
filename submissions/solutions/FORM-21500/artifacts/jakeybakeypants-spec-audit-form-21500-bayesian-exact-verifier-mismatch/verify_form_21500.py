import fractions
import math
import random
import statistics


def log_sigmoid(z: float) -> float:
    if z >= 0.0:
        return -math.log1p(math.exp(-z))
    return z - math.log1p(math.exp(z))


def log_unnorm_logistic_posterior(theta: float, xs: list[float], ys: list[int]) -> float:
    log_prior = -0.5 * theta * theta
    log_lik = 0.0
    for x, y in zip(xs, ys):
        z = theta * x
        if y == 1:
            log_lik += log_sigmoid(z)
        else:
            log_lik += log_sigmoid(-z)
    return log_prior + log_lik


def simpson_posterior_mean(xs: list[float], ys: list[int], bound: float = 10.0, steps: int = 4000) -> float:
    h = (2.0 * bound) / steps
    log_vals = []
    thetas = []
    for i in range(steps + 1):
        t = -bound + i * h
        thetas.append(t)
        log_vals.append(log_unnorm_logistic_posterior(t, xs, ys))
    max_lv = max(log_vals)
    weights = [1.0 if (i == 0 or i == steps) else (4.0 if i % 2 == 1 else 2.0) for i in range(steps + 1)]
    z_sum = 0.0
    m_sum = 0.0
    for w, t, lv in zip(weights, thetas, log_vals):
        p = math.exp(lv - max_lv)
        z_sum += w * p
        m_sum += w * t * p
    return m_sum / z_sum


def importance_sampling_mean(xs: list[float], ys: list[int], n_samples: int, seed: int) -> float:
    rng = random.Random(seed)
    log_w = []
    thetas = []
    for _ in range(n_samples):
        t = rng.gauss(0.0, 1.0)
        thetas.append(t)
        lw = 0.0
        for x, y in zip(xs, ys):
            z = t * x
            lw += log_sigmoid(z) if y == 1 else log_sigmoid(-z)
        log_w.append(lw)
    max_lw = max(log_w)
    ws = [math.exp(lw - max_lw) for lw in log_w]
    total_w = sum(ws)
    return sum(w * t for w, t in zip(ws, thetas)) / total_w


def metropolis_hastings_mean(xs: list[float], ys: list[int], n_steps: int, burn: int, seed: int) -> float:
    rng = random.Random(seed)
    cur = 0.0
    cur_lp = log_unnorm_logistic_posterior(cur, xs, ys)
    kept = []
    for step in range(n_steps + burn):
        prop = cur + rng.gauss(0.0, 0.8)
        prop_lp = log_unnorm_logistic_posterior(prop, xs, ys)
        if math.log(rng.random()) < (prop_lp - cur_lp):
            cur = prop
            cur_lp = prop_lp
        if step >= burn:
            kept.append(cur)
    return sum(kept) / len(kept)


def main() -> None:
    xs = [1.0, 0.5, -0.5, 1.5, -1.0]
    ys = [1, 1, 0, 1, 0]
    ref_mean = simpson_posterior_mean(xs, ys)
    exact_tol = 1e-12

    is_errors = []
    for s in range(100, 120):
        est = importance_sampling_mean(xs, ys, n_samples=2000, seed=s)
        is_errors.append(abs(est - ref_mean))

    mh_errors = []
    for s in range(200, 220):
        est = metropolis_hastings_mean(xs, ys, n_steps=4000, burn=500, seed=s)
        mh_errors.append(abs(est - ref_mean))

    is_pass_exact = sum(1 for e in is_errors if e <= exact_tol)
    mh_pass_exact = sum(1 for e in mh_errors if e <= exact_tol)

    # Loophole A: Conjugate Beta-Binomial model achieves exact zero error in Fraction arithmetic
    alpha0, beta0 = 2, 3
    successes, trials = 7, 10
    conjugate_exact = fractions.Fraction(alpha0 + successes, alpha0 + beta0 + trials)
    conjugate_submitted = fractions.Fraction(9, 15)
    conjugate_err = abs(conjugate_submitted - conjugate_exact)

    # Loophole B: Fixed-seed search on tiny N=20 Monte Carlo matches reference closely on one seed
    # while failing badly out-of-sample across fresh seeds.
    best_seed = -1
    best_err = float('inf')
    for s in range(5000):
        est = importance_sampling_mean(xs, ys, n_samples=20, seed=s)
        err = abs(est - ref_mean)
        if err < best_err:
            best_err = err
            best_seed = s
    fresh_errors = [abs(importance_sampling_mean(xs, ys, n_samples=20, seed=10000 + k) - ref_mean) for k in range(20)]
    fresh_rmse = math.sqrt(sum(e * e for e in fresh_errors) / len(fresh_errors))

    print('=== FORM-21500 Spec Audit Quantitative Proof ===')
    print(f'Non-conjugate Bayesian logistic posterior reference mean: {ref_mean:.12f}')
    print(f'Exact verifier tolerance: {exact_tol:.1e}')
    print(f'1) Valid IS (N=2000, 20 seeds) |err| mean={statistics.mean(is_errors):.6f}, min={min(is_errors):.6f}, exact_pass={is_pass_exact}/20')
    print(f'2) Valid MH (N=4000, 20 seeds) |err| mean={statistics.mean(mh_errors):.6f}, min={min(mh_errors):.6f}, exact_pass={mh_pass_exact}/20')
    print(f'3) Trivial conjugate Beta-Binomial loophole |err|={float(conjugate_err):.16f} (Fraction={conjugate_err}) -> PASSES exact_numeric_verifier')
    print(f'4) Overfit N=20 IS seed={best_seed} |err|={best_err:.8f}, but 20 fresh seeds RMSE={fresh_rmse:.6f} ({fresh_rmse / max(best_err, 1e-12):.1f}x worse)')


if __name__ == '__main__':
    main()
