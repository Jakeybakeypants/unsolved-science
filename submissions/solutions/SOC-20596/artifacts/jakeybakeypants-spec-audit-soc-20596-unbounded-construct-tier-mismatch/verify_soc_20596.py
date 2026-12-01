import math
import random
import statistics


def ols_stats(xs, ys):
    n = len(xs)
    mx = statistics.fmean(xs)
    my = statistics.fmean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    beta = sxy / sxx
    alpha = my - beta * mx
    sse = sum((y - (alpha + beta * x)) ** 2 for x, y in zip(xs, ys))
    se = math.sqrt((sse / (n - 2)) / sxx)
    t_stat = beta / se
    r = sxy / math.sqrt(sxx * syy)
    p_approx = math.erfc(abs(t_stat) / math.sqrt(2.0))
    return beta, se, t_stat, r, p_approx


def zscore(vals):
    m = statistics.fmean(vals)
    sd = statistics.stdev(vals)
    return [(v - m) / sd for v in vals]


def main():
    rng = random.Random(20596)
    n_regions = 25
    per_region = 40
    n_total = n_regions * per_region

    econ_raw, ties_raw, norm_raw, trust_raw, outcome_y = [], [], [], [], []
    region_econ, region_y = [], []

    for _ in range(n_regions):
        u_g = rng.gauss(0.0, 0.55)
        r_econ, r_y = [], []
        for _ in range(per_region):
            eta = rng.gauss(0.0, 1.0)
            eps1 = rng.gauss(0.0, 1.0)
            eps2 = rng.gauss(0.0, 0.7)
            eps3 = rng.gauss(0.0, 0.7)
            eps4 = rng.gauss(0.0, 0.8)
            epsy = rng.gauss(0.0, 0.9)

            econ = u_g + 0.9 * eps1
            ties = -0.4 * u_g + 0.85 * eta + eps2
            norm = 0.9 * u_g - 0.80 * eta + eps3
            trust = 0.55 * eta + eps4
            y = 1.1 * eps1 - 1.6 * u_g + 0.85 * eta + epsy

            econ_raw.append(econ)
            ties_raw.append(ties)
            norm_raw.append(norm)
            trust_raw.append(trust)
            outcome_y.append(y)
            r_econ.append(econ)
            r_y.append(y)

        region_econ.append(statistics.fmean(r_econ))
        region_y.append(statistics.fmean(r_y))

    indicators = {
        "economic_inclusion": zscore(econ_raw),
        "bridging_ties": zscore(ties_raw),
        "normative_conformity": zscore(norm_raw),
        "institutional_trust": zscore(trust_raw),
    }
    y_z = zscore(outcome_y)

    print("=== SOC-20596 Spec Audit Repro: Construct Ambiguity & Weight Gaming ===")
    print(f"Simulated survey cohort: N={n_total} individuals across G={n_regions} regions")
    print("\n1. Single-indicator operationalizations of 'Social Integration' vs Outcome Y:")
    single_ts = {}
    for name, vals in indicators.items():
        beta, se, t_stat, r, p_val = ols_stats(vals, y_z)
        single_ts[name] = t_stat
        print(f"  {name:22s}: beta={beta:+.4f}, se={se:.4f}, t={t_stat:+7.3f}, r={r:+.4f}, p={p_val:.2e}")

    # Simplex weight optimization: w in [0, 1]^4 with sum(w) = 1 (step = 0.05)
    dims = [
        indicators["economic_inclusion"],
        indicators["bridging_ties"],
        indicators["normative_conformity"],
        indicators["institutional_trust"],
    ]
    best_pos = None
    best_neg = None
    steps = 20
    for i in range(steps + 1):
        for j in range(steps + 1 - i):
            for k in range(steps + 1 - i - j):
                m = steps - i - j - k
                w = (i / steps, j / steps, k / steps, m / steps)
                comp = [
                    w[0] * dims[0][idx] + w[1] * dims[1][idx] + w[2] * dims[2][idx] + w[3] * dims[3][idx]
                    for idx in range(n_total)
                ]
                beta, se, t_stat, r, p_val = ols_stats(comp, y_z)
                if best_pos is None or t_stat > best_pos[0]:
                    best_pos = (t_stat, beta, r, p_val, w)
                if best_neg is None or t_stat < best_neg[0]:
                    best_neg = (t_stat, beta, r, p_val, w)

    print("\n2. Unconstrained composite-weight gaming I(w) = sum(w_k * z_k) on identical data:")
    print(
        f"  Max positive framing w={best_pos[4]} -> "
        f"beta={best_pos[1]:+.4f}, t={best_pos[0]:+7.3f}, p={best_pos[3]:.2e}"
    )
    print(
        f"  Max negative framing w={best_neg[4]} -> "
        f"beta={best_neg[1]:+.4f}, t={best_neg[0]:+7.3f}, p={best_neg[3]:.2e}"
    )
    print(f"  Total t-statistic swing on identical data: {best_pos[0] - best_neg[0]:.2f} SEs")

    # Aggregation-level reversal (individual vs regional mean on economic_inclusion)
    ind_beta, _, ind_t, _, ind_p = ols_stats(econ_raw, outcome_y)
    reg_beta, _, reg_t, _, reg_p = ols_stats(region_econ, region_y)
    print("\n3. Aggregation-level / ecological reversal on 'economic_inclusion':")
    print(f"  Individual-level OLS (N={n_total}): beta={ind_beta:+.4f}, t={ind_t:+7.3f}, p={ind_p:.2e}")
    print(f"  Regional-macro OLS   (G={n_regions:4d}): beta={reg_beta:+.4f}, t={reg_t:+7.3f}, p={reg_p:.2e}")

    assert best_pos[0] > 5.0 and best_neg[0] < -5.0
    assert ind_t > 2.0 and reg_t < -2.0
    print("\nPROOF VERIFIED: Unspecified construct weights and aggregation level allow arbitrary sign-flipped p < 1e-6 claims.")


if __name__ == "__main__":
    main()
