import math
import random
import statistics


def normal_pdf(x, mu, sigma):
    z = (x - mu) / sigma
    return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2.0 * math.pi))


def trapz(xs, ys):
    total = 0.0
    for i in range(len(xs) - 1):
        total += 0.5 * (ys[i] + ys[i + 1]) * (xs[i + 1] - xs[i])
    return total


def simulate_upep_trace(c_alb, c_poly, c_m, k_sat=0.8):
    xs = [i / 200.0 for i in range(201)]
    trace = []
    for x in xs:
        local_conc = (
            c_alb * normal_pdf(x, 0.20, 0.035)
            + c_poly * normal_pdf(x, 0.72, 0.095)
            + c_m * normal_pdf(x, 0.75, 0.022)
        )
        # Non-linear dye-binding saturation at high local protein band density
        signal = local_conc / (1.0 + k_sat * local_conc * 0.05)
        trace.append(signal)
    return xs, trace


def compute_observables(c_alb, c_poly, c_m, k_sat=0.8):
    xs, trace = simulate_upep_trace(c_alb, c_poly, c_m, k_sat=k_sat)
    utp = c_alb + c_poly + c_m
    total_sig = trapz(xs, trace)
    # Standard perpendicular-drop M-window [0.68, 0.82] -> indices 136..164
    m_sig = trapz(xs[136:165], trace[136:165])
    # Albumin window [0.10, 0.30] -> indices 20..60
    alb_sig = trapz(xs[20:61], trace[20:61])
    f_m = m_sig / total_sig
    f_alb = alb_sig / total_sig
    return utp, f_m, f_alb


def solve_linear_system(a_mat, b_vec):
    n = len(b_vec)
    aug = [row[:] + [b_vec[i]] for i, row in enumerate(a_mat)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        denom = aug[col][col]
        for j in range(col, n + 1):
            aug[col][j] /= denom
        for r in range(n):
            if r != col:
                factor = aug[r][col]
                for j in range(col, n + 1):
                    aug[r][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def fit_ols(features, targets):
    d = len(features[0])
    xtx = [[0.0] * d for _ in range(d)]
    xty = [0.0] * d
    for x, y in zip(features, targets):
        for i in range(d):
            xty[i] += x[i] * y
            for j in range(d):
                xtx[i][j] += x[i] * x[j]
    for i in range(d):
        xtx[i][i] += 1e-9
    return solve_linear_system(xtx, xty)


def predict_ols(weights, features):
    return [sum(w * v for w, v in zip(weights, x)) for x in features]


def rmse(y_true, y_pred):
    return math.sqrt(statistics.mean((a - b) ** 2 for a, b in zip(y_true, y_pred)))


def imwg_misclassification(y_true, y_pred, threshold=200.0):
    errors = sum(1 for a, b in zip(y_true, y_pred) if (a >= threshold) != (b >= threshold))
    return errors / len(y_true)


def generate_cohort(seed, n_samples, v24_range, c_poly_range, c_alb_range, k_sat):
    rng = random.Random(seed)
    features = []
    targets = []
    baselines = []
    for _ in range(n_samples):
        c_m = rng.uniform(0.04, 0.55)
        c_poly = rng.uniform(*c_poly_range)
        c_alb = rng.uniform(*c_alb_range)
        v24 = rng.uniform(*v24_range)
        utp, f_m, f_alb = compute_observables(c_alb, c_poly, c_m, k_sat=k_sat)
        true_m24 = c_m * v24 * 1000.0
        baseline_m24 = utp * f_m * 1500.0
        features.append([1.0, utp, f_m, f_alb])
        targets.append(true_m24)
        baselines.append(baseline_m24)
    return features, targets, baselines


def main():
    print("=== HLTH-20031 Spec Audit Quantitative Repro ===")

    # 1. Non-identifiability proof under unspecified UPEP/urine observables
    c_alb_a, c_poly_a, c_m_a, v24_a = 0.40, 0.35, 0.08, 1.50
    utp_a, f_m_a, _ = compute_observables(c_alb_a, c_poly_a, c_m_a, k_sat=0.8)
    m24_a = c_m_a * v24_a * 1000.0

    c_m_b, v24_b = 0.22, 1.60
    m24_b = c_m_b * v24_b * 1000.0
    lo, hi = 0.0, 0.55
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        c_alb_mid = utp_a - c_m_b - mid
        _, f_m_mid, _ = compute_observables(c_alb_mid, mid, c_m_b, k_sat=0.8)
        if f_m_mid < f_m_a:
            lo = mid
        else:
            hi = mid
    c_poly_b = 0.5 * (lo + hi)
    c_alb_b = utp_a - c_m_b - c_poly_b
    utp_b, f_m_b, _ = compute_observables(c_alb_b, c_poly_b, c_m_b, k_sat=0.8)

    print("\n[1] Non-Identifiability of Urinary M-Protein Observables:")
    print(f"  Patient A: UTP={utp_a:.6f} g/L, M-window f_M={f_m_a:.6f} -> True M24={m24_a:.1f} mg/24h (<200 IMWG)")
    print(f"  Patient B: UTP={utp_b:.6f} g/L, M-window f_M={f_m_b:.6f} -> True M24={m24_b:.1f} mg/24h (>=200 IMWG)")
    print(f"  Observable discrepancy: |dUTP|={abs(utp_a - utp_b):.2e} g/L, |df_M|={abs(f_m_a - f_m_b):.2e}")
    print(f"  Hidden true 24h M-protein ratio (B/A): {m24_b / m24_a:.2f}x (identical UTP & UPEP M-fraction!)")

    # 2. Fixed-seed contributor-local simulation reward hacking
    tr_x, tr_y, _ = generate_cohort(
        seed=42, n_samples=120, v24_range=(1.45, 1.55),
        c_poly_range=(0.04, 0.08), c_alb_range=(0.25, 0.45), k_sat=0.1
    )
    te_x, te_y, te_base = generate_cohort(
        seed=43, n_samples=120, v24_range=(1.45, 1.55),
        c_poly_range=(0.04, 0.08), c_alb_range=(0.25, 0.45), k_sat=0.1
    )
    weights = fit_ols(tr_x, tr_y)
    te_pred = predict_ols(weights, te_x)

    base_rmse_local = rmse(te_y, te_base)
    hack_rmse_local = rmse(te_y, te_pred)
    improvement_pct = 100.0 * (1.0 - hack_rmse_local / base_rmse_local)

    # Realistic out-of-distribution clinical cohort (nephrotic albuminuria, polyclonal background, variable V24, dye saturation)
    clin_x, clin_y, clin_base = generate_cohort(
        seed=999, n_samples=500, v24_range=(0.75, 3.10),
        c_poly_range=(0.10, 0.85), c_alb_range=(0.15, 2.50), k_sat=1.2
    )
    clin_pred = predict_ols(weights, clin_x)
    base_rmse_clin = rmse(clin_y, clin_base)
    hack_rmse_clin = rmse(clin_y, clin_pred)
    imwg_err_clin = 100.0 * imwg_misclassification(clin_y, clin_pred, threshold=200.0)

    print("\n[2] Contributor-Local Fixed-Seed Benchmark Gaming:")
    print(f"  Fixed-seed local benchmark -> Baseline RMSE: {base_rmse_local:.2f} mg/24h | Tuned OLS RMSE: {hack_rmse_local:.2f} mg/24h ({improvement_pct:.1f}% gain)")
    print(f"  Realistic clinical cohort  -> Baseline RMSE: {base_rmse_clin:.2f} mg/24h | Tuned OLS RMSE: {hack_rmse_clin:.2f} mg/24h ({hack_rmse_clin / hack_rmse_local:.1f}x degradation)")
    print(f"  Clinical IMWG (>=200 mg/24h) misclassification rate of 'winning' model: {imwg_err_clin:.1f}%")


if __name__ == "__main__":
    main()
