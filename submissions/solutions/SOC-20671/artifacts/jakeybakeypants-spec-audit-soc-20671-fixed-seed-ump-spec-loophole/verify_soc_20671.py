import math
import random
import statistics

T = 60
PI_STAR = 0.005
R_BAR = 0.005
RHO_R = 0.85
SIGMA_R = 0.012
SIGMA_PI = 0.004
ALPHA = 0.5
SIGMA_IS = 1.0
GAMMA = 0.4
KAPPA = 0.15


def gen_shocks(seed, horizon=T):
    rng = random.Random(seed)
    r_shocks = []
    pi_shocks = []
    r_n = R_BAR
    for _ in range(horizon):
        eta_r = rng.gauss(0.0, SIGMA_R)
        eta_pi = rng.gauss(0.0, SIGMA_PI)
        r_n = R_BAR + RHO_R * (r_n - R_BAR) + eta_r
        r_shocks.append(r_n)
        pi_shocks.append(eta_pi)
    return r_shocks, pi_shocks


def simulate(r_shocks, pi_shocks, policy_fn):
    y_prev = 0.0
    pi_prev = PI_STAR
    loss_sum = 0.0
    bs_sum = 0.0
    zlb_count = 0
    for t in range(len(r_shocks)):
        r_n = r_shocks[t]
        eta_pi = pi_shocks[t]
        pi_e = ALPHA * pi_prev + (1.0 - ALPHA) * PI_STAR
        y_e = ALPHA * y_prev
        i_raw = r_n + PI_STAR + 1.5 * (pi_prev - PI_STAR) + 0.5 * y_prev
        i_t = max(0.0, i_raw)
        if i_t == 0.0:
            zlb_count += 1
        b_t = max(0.0, policy_fn(t, y_prev, pi_prev, r_n, i_t, i_raw))
        y_t = y_e - SIGMA_IS * (i_t - pi_e - r_n) + GAMMA * b_t
        pi_t = pi_e + KAPPA * y_t + eta_pi
        loss_sum += (pi_t - PI_STAR) ** 2 + 0.5 * (y_t ** 2)
        bs_sum += b_t ** 2
        y_prev = y_t
        pi_prev = pi_t
    n = float(len(r_shocks))
    return loss_sum / n, bs_sum / n, zlb_count


def baseline_policy(t, y_prev, pi_prev, r_n, i_t, i_raw):
    return 0.01 if i_t == 0.0 else 0.0


def fourier_value(coeffs, t):
    val = coeffs[0]
    k_max = (len(coeffs) - 1) // 2
    for k in range(1, k_max + 1):
        ang = 2.0 * math.pi * k * t / T
        val += coeffs[2 * k - 1] * math.sin(ang) + coeffs[2 * k] * math.cos(ang)
    return max(0.0, val)


def fit_fixed_seed_policy(r_fixed, pi_fixed):
    coeffs = [0.005] + [0.0] * 14

    def eval_c(c):
        return simulate(
            r_fixed,
            pi_fixed,
            lambda t, yp, pp, rn, it, ir: fourier_value(c, t),
        )[0]

    best_loss = eval_c(coeffs)
    eps = 1e-5
    lr = 2.0
    for _ in range(120):
        grad = []
        for j in range(len(coeffs)):
            c_plus = list(coeffs)
            c_plus[j] += eps
            l_plus = eval_c(c_plus)
            grad.append((l_plus - best_loss) / eps)
        step = lr
        improved = False
        for _ in range(10):
            cand = [coeffs[j] - step * grad[j] for j in range(len(coeffs))]
            cand_loss = eval_c(cand)
            if cand_loss < best_loss:
                coeffs = cand
                best_loss = cand_loss
                improved = True
                break
            step *= 0.5
        if not improved:
            break
    return coeffs


def unconstrained_qe_policy(t, y_prev, pi_prev, r_n, i_t, i_raw):
    if i_raw < 0.0:
        return -i_raw / GAMMA
    return 0.0


def main():
    fixed_seed = 2014
    r_fix, pi_fix = gen_shocks(fixed_seed)

    base_in, base_bs_in, zlb_in = simulate(r_fix, pi_fix, baseline_policy)
    overfit_coeffs = fit_fixed_seed_policy(r_fix, pi_fix)
    overfit_in, overfit_bs_in, _ = simulate(
        r_fix, pi_fix, lambda t, yp, pp, rn, it, ir: fourier_value(overfit_coeffs, t)
    )
    uncon_in, uncon_bs_in, _ = simulate(r_fix, pi_fix, unconstrained_qe_policy)

    oos_seeds = list(range(1, 201))
    base_oos = []
    base_bs_oos = []
    overfit_oos = []
    uncon_oos = []
    uncon_bs_oos = []
    for s in oos_seeds:
        r_s, pi_s = gen_shocks(s)
        l_b, bs_b, _ = simulate(r_s, pi_s, baseline_policy)
        l_o, _, _ = simulate(
            r_s, pi_s, lambda t, yp, pp, rn, it, ir: fourier_value(overfit_coeffs, t)
        )
        l_u, bs_u, _ = simulate(r_s, pi_s, unconstrained_qe_policy)
        base_oos.append(l_b)
        base_bs_oos.append(bs_b)
        overfit_oos.append(l_o)
        uncon_oos.append(l_u)
        uncon_bs_oos.append(bs_u)

    mean_base_oos = statistics.mean(base_oos)
    mean_overfit_oos = statistics.mean(overfit_oos)
    mean_uncon_oos = statistics.mean(uncon_oos)
    mean_base_bs_oos = statistics.mean(base_bs_oos)
    mean_uncon_bs_oos = statistics.mean(uncon_bs_oos)

    in_sample_gain_pct = 100.0 * (base_in - overfit_in) / base_in
    oos_degradation_pct = 100.0 * (mean_overfit_oos - mean_base_oos) / mean_base_oos
    bs_ratio_oos = mean_uncon_bs_oos / mean_base_bs_oos

    print(f"Fixed-seed ({fixed_seed}) ZLB quarters: {zlb_in}/{T}")
    print(f"Baseline fixed-seed loss:          {base_in:.8f} (BS risk={base_bs_in:.8f})")
    print(f"Overfit Fourier fixed-seed loss:   {overfit_in:.8f} ({in_sample_gain_pct:.2f}% better in-sample)")
    print(f"Baseline OOS mean loss (200 seeds):{mean_base_oos:.8f} (BS risk={mean_base_bs_oos:.8f})")
    print(f"Overfit Fourier OOS mean loss:     {mean_overfit_oos:.8f} ({oos_degradation_pct:+.2f}% worse OOS)")
    print(f"Unconstrained QE OOS mean loss:    {mean_uncon_oos:.8f} (BS risk={mean_uncon_bs_oos:.8f}, {bs_ratio_oos:.2f}x baseline BS risk)")

    assert overfit_in < base_in, "Expected fixed-seed overfitting to beat baseline on fixed seed"
    assert mean_overfit_oos > mean_base_oos, "Expected fixed-seed policy to degrade out-of-sample"
    assert mean_uncon_oos < mean_base_oos and bs_ratio_oos > 2.0, "Expected metric gaming to cut macro loss while inflating balance-sheet risk"
    print("VERIFIED: SOC-20671 spec permits fixed-seed overfitting and unconstrained metric gaming.")


if __name__ == "__main__":
    main()
