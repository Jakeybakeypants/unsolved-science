import math
import random
import statistics


def f1_and_acc(y_true, y_pred):
    tp = sum(1 for t, p in zip(y_true, y_pred) if t and p)
    fp = sum(1 for t, p in zip(y_true, y_pred) if not t and p)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t and not p)
    tn = sum(1 for t, p in zip(y_true, y_pred) if not t and not p)
    n = len(y_true)
    acc = (tp + tn) / n
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2.0 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / (n * n)
    kappa = (acc - pe) / (1.0 - pe) if pe < 1.0 else 0.0
    return acc, f1, kappa, fp, fn


def r2_and_rmse(y_true, y_pred):
    mean_y = statistics.fmean(y_true)
    ss_res = sum((t - p) ** 2 for t, p in zip(y_true, y_pred))
    ss_tot = sum((t - mean_y) ** 2 for t in y_true)
    rmse = math.sqrt(ss_res / len(y_true))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0.0 else 0.0
    return r2, rmse


def knn_predict(train_x, train_y, test_x, k=3):
    preds = []
    for q in test_x:
        dists = []
        for tx, ty in zip(train_x, train_y):
            d2 = (q[0] - tx[0]) ** 2 + (q[1] - tx[1]) ** 2 + (q[2] - tx[2]) ** 2
            dists.append((d2, ty))
        dists.sort(key=lambda item: item[0])
        preds.append(sum(item[1] for item in dists[:k]) / k)
    return preds


def run_observable_conflation_demo(rng):
    textures = [
        ("sand", 14.0),
        ("loam", 9.5),
        ("clay", 6.5),
    ]
    true_affected = []
    proxy_ec15_only = []
    proxy_ece_only = []
    sodic_non_saline_flags = []

    for _ in range(360):
        _, conv_factor = textures[rng.randrange(len(textures))]
        ec_e = rng.uniform(0.5, 9.0)
        sar = rng.uniform(1.0, 22.0)
        ec_15 = (ec_e / conv_factor) * rng.uniform(0.90, 1.10)

        is_saline = ec_e >= 4.0
        is_sodic = sar >= 13.0
        is_salt_affected = is_saline or is_sodic

        true_affected.append(is_salt_affected)
        proxy_ec15_only.append(ec_15 >= (4.0 / 9.5))
        proxy_ece_only.append(is_saline)
        sodic_non_saline_flags.append((not is_saline) and is_sodic)

    acc_15, f1_15, kap_15, fp_15, fn_15 = f1_and_acc(true_affected, proxy_ec15_only)
    acc_ece, f1_ece, kap_ece, fp_ece, fn_ece = f1_and_acc(true_affected, proxy_ece_only)
    sodic_only_count = sum(1 for x in sodic_non_saline_flags if x)
    sodic_missed_by_ec15 = sum(
        1 for s, p in zip(sodic_non_saline_flags, proxy_ec15_only) if s and not p
    )
    disagreement = sum(
        1 for a, b in zip(proxy_ec15_only, proxy_ece_only) if a != b
    ) / len(true_affected)

    print("=== PART 1: SOIL SALINITY / SODICITY OBSERVABLE CONFLATION (N=360) ===")
    print(f"Proxy A (uncalibrated EC1:5 >= 0.421 dS/m) vs FAO (ECe>=4 or SAR>=13): "
          f"acc={acc_15:.3f}, F1={f1_15:.3f}, kappa={kap_15:.3f}, FP={fp_15}, FN={fn_15}")
    print(f"Proxy B (texture-corrected ECe >= 4.0 dS/m) vs FAO (ECe>=4 or SAR>=13): "
          f"acc={acc_ece:.3f}, F1={f1_ece:.3f}, kappa={kap_ece:.3f}, FP={fp_ece}, FN={fn_ece}")
    print(f"Proxy A vs Proxy B label disagreement across textures: {disagreement * 100:.1f}%")
    print(f"Sodic non-saline soils (ECe<4, SAR>=13): {sodic_only_count}; "
          f"missed by EC1:5 proxy: {sodic_missed_by_ec15}/{sodic_only_count}")


def run_spatial_leakage_demo(rng):
    basin_means = [1.5, 9.5, 2.2, 11.8, 3.0, 8.4]
    samples_x = []
    samples_y = []
    basins = []

    for b_idx, b_mean in enumerate(basin_means):
        cx = b_idx * 25.0
        cy = (b_idx % 2) * 20.0
        for _ in range(40):
            u = rng.uniform(-1.0, 1.0)
            v = rng.uniform(-1.0, 1.0)
            spectral_proxy = rng.gauss(0.0, 1.0)
            ec_e = b_mean + 0.8 * u - 0.6 * v + rng.gauss(0.0, 0.35)
            samples_x.append((cx + u, cy + v, spectral_proxy))
            samples_y.append(ec_e)
            basins.append(b_idx)

    n = len(samples_y)
    indices = list(range(n))
    rng.shuffle(indices)
    random_preds = [0.0] * n
    folds = 5
    for f in range(folds):
        test_idx = set(indices[f::folds])
        tr_x = [samples_x[i] for i in range(n) if i not in test_idx]
        tr_y = [samples_y[i] for i in range(n) if i not in test_idx]
        te_list = [i for i in range(n) if i in test_idx]
        te_x = [samples_x[i] for i in te_list]
        preds = knn_predict(tr_x, tr_y, te_x, k=3)
        for i, p in zip(te_list, preds):
            random_preds[i] = p
    r2_rand, rmse_rand = r2_and_rmse(samples_y, random_preds)

    spatial_preds = [0.0] * n
    for b_idx in range(len(basin_means)):
        tr_x = [samples_x[i] for i in range(n) if basins[i] != b_idx]
        tr_y = [samples_y[i] for i in range(n) if basins[i] != b_idx]
        te_list = [i for i in range(n) if basins[i] == b_idx]
        te_x = [samples_x[i] for i in te_list]
        preds = knn_predict(tr_x, tr_y, te_x, k=3)
        for i, p in zip(te_list, preds):
            spatial_preds[i] = p
    r2_spat, rmse_spat = r2_and_rmse(samples_y, spatial_preds)

    print("\n=== PART 2: SPATIAL AUTOCORRELATION LEAKAGE IN IN-SILICO SCREENING (N=240) ===")
    print(f"Random 5-fold CV (unblocked): R2={r2_rand:.3f}, RMSE={rmse_rand:.3f} dS/m")
    print(f"Leave-One-Basin-Out Spatial CV: R2={r2_spat:.3f}, RMSE={rmse_spat:.3f} dS/m")
    print(f"Metric inflation gap (Random R2 - Spatial R2): {r2_rand - r2_spat:.3f}")


def main():
    rng = random.Random(42)
    run_observable_conflation_demo(rng)
    run_spatial_leakage_demo(rng)


if __name__ == "__main__":
    main()
