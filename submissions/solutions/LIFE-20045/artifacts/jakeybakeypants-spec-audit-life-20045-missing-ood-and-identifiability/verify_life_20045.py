import math
import random

SITE_BASE = [4.0, 6.2, 8.6, 11.2]


def true_yield(base, rain, t_mean, hdd):
    f_w = 1.0 - math.exp(-0.0045 * rain)
    f_t = math.exp(-((t_mean - 22.0) / 8.0) ** 2)
    f_heat = math.exp(-0.055 * hdd)
    return base * (0.35 + 0.65 * f_w) * f_t * f_heat


def generate_dataset(rng, n_per_site, ood=False):
    rows = []
    for s_idx, base in enumerate(SITE_BASE):
        for _ in range(n_per_site):
            if not ood:
                rain = rng.uniform(360.0, 760.0)
                t_mean = rng.uniform(17.0, 25.0)
                hdd = max(0.0, (t_mean - 22.5) * 1.4 + rng.gauss(0.0, 0.25))
            else:
                rain = rng.uniform(180.0, 420.0)
                t_mean = rng.uniform(24.5, 32.0)
                hdd = max(0.0, (t_mean - 22.5) * 4.5 + rng.uniform(4.0, 14.0))
            y = max(0.1, true_yield(base, rain, t_mean, hdd) + rng.gauss(0.0, 0.12))
            rows.append((s_idx, base, rain, t_mean, hdd, y))
    return rows


def raw_features(row):
    _, base, rain, t_mean, hdd, _ = row
    return [base, rain, t_mean, t_mean * t_mean, hdd]


def fit_scaler(rows):
    feats = [raw_features(r) for r in rows]
    n = len(feats)
    d = len(feats[0])
    means = [sum(f[j] for f in feats) / n for j in range(d)]
    stds = []
    for j in range(d):
        var = sum((f[j] - means[j]) ** 2 for f in feats) / n
        stds.append(math.sqrt(var) if var > 1e-12 else 1.0)
    return means, stds


def design_matrix(rows, means, stds):
    mat = []
    for r in rows:
        rf = raw_features(r)
        mat.append([1.0] + [(rf[j] - means[j]) / stds[j] for j in range(len(rf))])
    return mat


def solve_linear(mat, rhs):
    n = len(rhs)
    aug = [mat[i][:] + [rhs[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        diag = aug[col][col]
        if abs(diag) < 1e-14:
            diag = 1e-14 if diag >= 0.0 else -1e-14
        for j in range(col, n + 1):
            aug[col][j] /= diag
        for r in range(n):
            if r != col and aug[r][col] != 0.0:
                factor = aug[r][col]
                for j in range(col, n + 1):
                    aug[r][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def mat_vec(mat, vec):
    return [sum(row[j] * vec[j] for j in range(len(vec))) for row in mat]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm2(v):
    return math.sqrt(dot(v, v))


def extreme_eigenpairs(mat):
    p = len(mat)
    v_max = [1.0 / math.sqrt(p) for _ in range(p)]
    for _ in range(40):
        w = mat_vec(mat, v_max)
        nrm = norm2(w)
        v_max = [x / nrm for x in w]
    lam_max = dot(v_max, mat_vec(mat, v_max))

    mat_reg = [row[:] for row in mat]
    for i in range(p):
        mat_reg[i][i] += 1e-12
    v_min = [(-1.0) ** i / math.sqrt(p) for i in range(p)]
    for _ in range(50):
        w = solve_linear(mat_reg, v_min)
        nrm = norm2(w)
        v_min = [x / nrm for x in w]
    lam_min = dot(v_min, mat_vec(mat, v_min))
    return lam_max, lam_min, v_min


def predict(X, beta):
    return [dot(row, beta) for row in X]


def rmse(y_true, y_pred):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / len(y_true))


def r2_score(y_true, y_pred):
    mean_y = sum(y_true) / len(y_true)
    ss_tot = sum((a - mean_y) ** 2 for a in y_true)
    ss_res = sum((a - b) ** 2 for a, b in zip(y_true, y_pred))
    return 1.0 - (ss_res / ss_tot if ss_tot > 1e-12 else 0.0)


def within_site_r2(rows, y_pred):
    scores = []
    for s_idx in range(len(SITE_BASE)):
        yt = [r[5] for r in rows if r[0] == s_idx]
        yp = [p for r, p in zip(rows, y_pred) if r[0] == s_idx]
        scores.append(r2_score(yt, yp))
    return sum(scores) / len(scores)


def main():
    rng = random.Random(20045)
    hist_rows = generate_dataset(rng, n_per_site=60, ood=False)
    ood_rows = generate_dataset(rng, n_per_site=60, ood=True)

    means, stds = fit_scaler(hist_rows)
    X_hist = design_matrix(hist_rows, means, stds)
    X_ood = design_matrix(ood_rows, means, stds)
    y_hist = [r[5] for r in hist_rows]
    y_ood = [r[5] for r in ood_rows]

    n_hist = len(X_hist)
    p = len(X_hist[0])
    M = [[sum(X_hist[k][i] * X_hist[k][j] for k in range(n_hist)) / n_hist for j in range(p)] for i in range(p)]
    rhs = [sum(X_hist[k][i] * y_hist[k] for k in range(n_hist)) / n_hist for i in range(p)]

    beta_ols = solve_linear(M, rhs)
    lam_max, lam_min, v_min = extreme_eigenpairs(M)
    cond = lam_max / max(lam_min, 1e-15)

    # Perturb beta_ols along the weakest identifiable direction v_min.
    # Increase in historical MSE is exactly delta^2 * lam_min = 0.0025.
    delta = 0.05 / math.sqrt(max(lam_min, 1e-12))
    beta_equiv = [b + delta * v for b, v in zip(beta_ols, v_min)]

    pred_ols_hist = predict(X_hist, beta_ols)
    pred_ols_ood = predict(X_ood, beta_ols)
    pred_eq_hist = predict(X_hist, beta_equiv)
    pred_eq_ood = predict(X_ood, beta_equiv)

    # Weather-blind site-mean lookup exploiting pooled R^2 metric
    site_means = []
    for s_idx in range(len(SITE_BASE)):
        ys = [r[5] for r in hist_rows if r[0] == s_idx]
        site_means.append(sum(ys) / len(ys))
    pred_naive_hist = [site_means[r[0]] for r in hist_rows]
    pred_naive_ood = [site_means[r[0]] for r in ood_rows]

    print("=== LIFE-20045 Spec Audit Proof: Unidentifiability, OOD Failure & Metric Gaming ===")
    print(f"Historical Design Matrix (1/N X^T X): lam_max={lam_max:.4f}, lam_min={lam_min:.6f}, cond={cond:.1f}")
    print("--- Equifinality Exploit (passing historical screening, diverging under OOD climate) ---")
    print(f"Model A (OLS)       | Hist RMSE={rmse(y_hist, pred_ols_hist):.4f}, Hist R2={r2_score(y_hist, pred_ols_hist):.4f} | OOD RMSE={rmse(y_ood, pred_ols_ood):.4f}, OOD R2={r2_score(y_ood, pred_ols_ood):.4f}")
    print(f"Model B (Equifinal) | Hist RMSE={rmse(y_hist, pred_eq_hist):.4f}, Hist R2={r2_score(y_hist, pred_eq_hist):.4f} | OOD RMSE={rmse(y_ood, pred_eq_ood):.4f}, OOD R2={r2_score(y_ood, pred_eq_ood):.4f}")
    print(f"Parameter L2 gap ||beta_A - beta_B||_2 = {delta:.2f} while Hist RMSE gap = {abs(rmse(y_hist, pred_eq_hist) - rmse(y_hist, pred_ols_hist)):.4f} t/ha")
    print("--- Pooled R^2 Metric Gaming (weather-blind site-mean lookup) ---")
    print(f"Site-Mean Lookup    | Pooled Hist R2={r2_score(y_hist, pred_naive_hist):.4f} vs Within-Site Hist R2={within_site_r2(hist_rows, pred_naive_hist):.4f} | OOD RMSE={rmse(y_ood, pred_naive_ood):.4f}, Within-Site OOD R2={within_site_r2(ood_rows, pred_naive_ood):.4f}")


if __name__ == "__main__":
    main()
