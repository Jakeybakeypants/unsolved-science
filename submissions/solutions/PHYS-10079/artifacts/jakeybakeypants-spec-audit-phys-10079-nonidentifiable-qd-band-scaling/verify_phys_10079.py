import math
import random

HBAR2_PI2_OVER_2M0 = 0.37603  # eV * nm^2
COULOMB_CONST = 1.43996       # eV * nm
EG = 1.74                     # eV (bulk CdSe-like gap)
ME_TRUE = 0.13
MH_TRUE = 0.45
EPS_TRUE = 9.5
P_TO_S_SCALE = (4.493409 / math.pi) ** 2


def e1_kane(r):
    te = HBAR2_PI2_OVER_2M0 / (ME_TRUE * r * r)
    ee = -0.5 * EG + math.sqrt(0.25 * EG * EG + EG * te)
    eh = HBAR2_PI2_OVER_2M0 / (MH_TRUE * r * r)
    ec = -1.8 * COULOMB_CONST / (EPS_TRUE * r)
    return EG + ee + eh + ec


def e2_kane(r):
    te = P_TO_S_SCALE * HBAR2_PI2_OVER_2M0 / (ME_TRUE * r * r)
    ee = -0.5 * EG + math.sqrt(0.25 * EG * EG + EG * te)
    eh = P_TO_S_SCALE * HBAR2_PI2_OVER_2M0 / (MH_TRUE * r * r)
    ec = -1.8 * COULOMB_CONST / (EPS_TRUE * r)
    return EG + ee + eh + ec


def e1_brus_parabolic(r):
    mu = (ME_TRUE * MH_TRUE) / (ME_TRUE + MH_TRUE)
    return EG + HBAR2_PI2_OVER_2M0 / (mu * r * r) - 1.8 * COULOMB_CONST / (EPS_TRUE * r)


def e1_finite_well_parabolic(r, params):
    a, delta, c = params
    r_eff = max(0.2, r + delta)
    return EG + a / (r_eff * r_eff) - c / r


def e2_finite_well_parabolic(r, params):
    a, delta, c = params
    r_eff = max(0.2, r + delta)
    return EG + P_TO_S_SCALE * a / (r_eff * r_eff) - c / r


def e1_powerlaw_surrogate(r, params):
    a, alpha = params
    return EG + a / (r ** alpha)


def rmse_mev(preds, targets):
    mse = sum((p - t) ** 2 for p, t in zip(preds, targets)) / len(targets)
    return 1000.0 * math.sqrt(mse)


def pattern_fit(loss_fn, init_params, init_steps, bounds, n_iters=260):
    params = list(init_params)
    steps = list(init_steps)
    best_loss = loss_fn(params)
    for _ in range(n_iters):
        improved = False
        for i in range(len(params)):
            for direction in (1.0, -1.0):
                cand = list(params)
                val = cand[i] + direction * steps[i]
                lo, hi = bounds[i]
                if val < lo:
                    val = lo
                elif val > hi:
                    val = hi
                cand[i] = val
                cand_loss = loss_fn(cand)
                if cand_loss < best_loss:
                    best_loss = cand_loss
                    params = cand
                    improved = True
                    break
        if not improved:
            steps = [s * 0.7 for s in steps]
    return params


def fit_poly_inv_r(rs, ys, degree=5, ridge=1e-9):
    m = degree + 1
    a = [[0.0] * m for _ in range(m)]
    b = [0.0] * m
    for r, y in zip(rs, ys):
        x = 1.0 / r
        feats = [x ** k for k in range(m)]
        for i in range(m):
            b[i] += feats[i] * y
            for j in range(m):
                a[i][j] += feats[i] * feats[j]
    for i in range(m):
        a[i][i] += ridge
    for col in range(m):
        piv = max(range(col, m), key=lambda r_idx: abs(a[r_idx][col]))
        a[col], a[piv] = a[piv], a[col]
        b[col], b[piv] = b[piv], b[col]
        diag = a[col][col]
        for j in range(col, m):
            a[col][j] /= diag
        b[col] /= diag
        for row in range(m):
            if row != col:
                factor = a[row][col]
                for j in range(col, m):
                    a[row][j] -= factor * a[col][j]
                b[row] -= factor * b[col]
    return b


def eval_poly_inv_r(r, weights):
    x = 1.0 / r
    return sum(w * (x ** k) for k, w in enumerate(weights))


def main():
    rng = random.Random(42)
    train_r = [1.2 + i * (3.8 / 24.0) for i in range(25)]
    train_e1 = []
    for r in train_r:
        r_noisy = r * (1.0 + rng.gauss(0.0, 0.025))
        e_noisy = e1_kane(r_noisy) + rng.gauss(0.0, 0.008)
        train_e1.append(e_noisy)

    test_r = [1.25 + i * (3.7 / 19.0) for i in range(20)]
    test_e1_true = [e1_kane(r) for r in test_r]
    test_e2_true = [e2_kane(r) for r in test_r]

    extrap_r = [0.85, 0.90, 0.95, 1.00, 1.05]
    extrap_e1_true = [e1_kane(r) for r in extrap_r]

    fw_params = pattern_fit(
        lambda p: sum((e1_finite_well_parabolic(r, p) - y) ** 2 for r, y in zip(train_r, train_e1)),
        [3.5, 0.8, 0.25],
        [0.6, 0.2, 0.1],
        [(0.1, 20.0), (0.0, 3.0), (0.0, 2.0)],
    )

    pl_params = pattern_fit(
        lambda p: sum((e1_powerlaw_surrogate(r, p) - y) ** 2 for r, y in zip(train_r, train_e1)),
        [2.0, 1.4],
        [0.4, 0.2],
        [(0.1, 10.0), (0.5, 3.0)],
    )

    poly_w = fit_poly_inv_r(train_r, train_e1, degree=5)

    brus_train_rmse = rmse_mev([e1_brus_parabolic(r) for r in train_r], train_e1)
    kane_train_rmse = rmse_mev([e1_kane(r) for r in train_r], train_e1)
    fw_train_rmse = rmse_mev([e1_finite_well_parabolic(r, fw_params) for r in train_r], train_e1)
    pl_train_rmse = rmse_mev([e1_powerlaw_surrogate(r, pl_params) for r in train_r], train_e1)
    poly_train_rmse = rmse_mev([eval_poly_inv_r(r, poly_w) for r in train_r], train_e1)

    fw_test_rmse = rmse_mev([e1_finite_well_parabolic(r, fw_params) for r in test_r], test_e1_true)
    pl_test_rmse = rmse_mev([e1_powerlaw_surrogate(r, pl_params) for r in test_r], test_e1_true)
    poly_test_rmse = rmse_mev([eval_poly_inv_r(r, poly_w) for r in test_r], test_e1_true)

    poly_extrap_rmse = rmse_mev([eval_poly_inv_r(r, poly_w) for r in extrap_r], extrap_e1_true)
    fw_e2_rmse = rmse_mev([e2_finite_well_parabolic(r, fw_params) for r in test_r], test_e2_true)

    print("=== PHYS-10079 Spec Audit: Causal Unidentifiability & Metric Gaming ===")
    print(f"Public Parabolic Brus Baseline Train RMSE (E1): {brus_train_rmse:.2f} meV")
    print(f"True Kane Nonparabolic Model Train RMSE (E1):   {kane_train_rmse:.2f} meV")
    print(f"Rival Parabolic Finite-Well Train RMSE (E1):    {fw_train_rmse:.2f} meV (0% band nonparabolicity)")
    print(f"Rival Power-Law Surrogate Train RMSE (E1):      {pl_train_rmse:.2f} meV (alpha={pl_params[1]:.3f}, no physics)")
    print(f"Fixed-Seed Deg-5 Poly (1/R) Train RMSE (E1):    {poly_train_rmse:.2f} meV (pure overfitting)")
    print()
    print(f"Hold-out E1 RMSE (1.25-4.95 nm): FiniteWell={fw_test_rmse:.2f} meV, PowerLaw={pl_test_rmse:.2f} meV, Poly={poly_test_rmse:.2f} meV")
    print(f"Extrapolation E1 RMSE (0.85-1.05 nm): Deg-5 Poly explodes to {poly_extrap_rmse:.2f} meV")
    print(f"Discriminating Secondary Observable E2(R) RMSE: Parabolic Finite-Well diverges by {fw_e2_rmse:.2f} meV!")
    print("Conclusion: Beating a baseline on E1(R) in a fixed-seed simulation cannot identify the physical cause.")


if __name__ == "__main__":
    main()
