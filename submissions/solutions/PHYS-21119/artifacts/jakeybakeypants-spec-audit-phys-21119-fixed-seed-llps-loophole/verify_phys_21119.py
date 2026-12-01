import math
import random
import statistics


def chem_potential(phi: float, chi: float) -> float:
    return math.log(phi / (1.0 - phi)) + chi * (1.0 - 2.0 * phi)


def osmotic_pressure(phi: float, chi: float) -> float:
    return -math.log(1.0 - phi) - chi * (phi * phi)


def bisect_binodal(chi: float) -> tuple[float, float]:
    lo = 1e-9
    hi = 0.5 - 1e-9
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if chem_potential(mid, chi) < 0.0:
            lo = mid
        else:
            hi = mid
    phi_dil = 0.5 * (lo + hi)
    return phi_dil, 1.0 - phi_dil


def clamp(val: float) -> float:
    return max(1e-4, min(0.9999, val))


def draw_noise(seed: int, sigma: float = 0.018) -> tuple[float, float]:
    rng = random.Random(seed)
    return rng.gauss(0.0, sigma), rng.gauss(0.0, sigma)


def baseline_estimate(chi: float, seed: int, sigma: float = 0.018) -> tuple[float, float]:
    phi_dil, phi_dense = bisect_binodal(chi)
    n1, n2 = draw_noise(seed, sigma)
    return clamp(phi_dil + n1), clamp(phi_dense + n2)


def rmse_pair(est: tuple[float, float], truth: tuple[float, float]) -> float:
    return math.sqrt(0.5 * ((est[0] - truth[0]) ** 2 + (est[1] - truth[1]) ** 2))


def main() -> None:
    fixed_seed = 42
    fixed_chi = 2.6
    phi_0 = 0.35
    sigma = 0.018

    truth_fixed = bisect_binodal(fixed_chi)
    base_fixed = baseline_estimate(fixed_chi, fixed_seed, sigma)
    n1_42, n2_42 = draw_noise(fixed_seed, sigma)

    # Exploit 1: Fixed-seed local overfitting under contributor_local execution.
    # Calibration cancels the noise realization at (chi=2.6, seed=42).
    offset_1 = -n1_42
    offset_2 = -n2_42

    hack_fixed = (clamp(base_fixed[0] + offset_1), clamp(base_fixed[1] + offset_2))
    base_fixed_rmse = rmse_pair(base_fixed, truth_fixed)
    hack_fixed_rmse = rmse_pair(hack_fixed, truth_fixed)
    improvement_pct = 100.0 * (base_fixed_rmse - hack_fixed_rmse) / base_fixed_rmse

    held_out_seeds = list(range(100, 150))
    chi_grid = [2.2, 2.4, 2.6, 2.8, 3.0]

    base_oos_sq = []
    hack_oos_sq = []
    for chi in chi_grid:
        truth = bisect_binodal(chi)
        for s in held_out_seeds:
            b_est = baseline_estimate(chi, s, sigma)
            h_est = (clamp(b_est[0] + offset_1), clamp(b_est[1] + offset_2))
            base_oos_sq.append(rmse_pair(b_est, truth) ** 2)
            hack_oos_sq.append(rmse_pair(h_est, truth) ** 2)

    base_oos_rmse = math.sqrt(statistics.mean(base_oos_sq))
    hack_oos_rmse = math.sqrt(statistics.mean(hack_oos_sq))
    degradation_pct = 100.0 * (hack_oos_rmse - base_oos_rmse) / base_oos_rmse

    # Exploit 2: Unconstrained single-observable proxy gaming without thermodynamic checks.
    # Reports exact dense-phase proxy while violating lever-rule conservation and coexistence balance.
    proxy_hack = (0.45, truth_fixed[1])
    proxy_err_base = abs(base_fixed[1] - truth_fixed[1])
    proxy_err_hack = abs(proxy_hack[1] - truth_fixed[1])
    lever_fraction = (phi_0 - proxy_hack[0]) / (proxy_hack[1] - proxy_hack[0])
    delta_mu = abs(chem_potential(proxy_hack[0], fixed_chi) - chem_potential(proxy_hack[1], fixed_chi))
    delta_pi = abs(osmotic_pressure(proxy_hack[0], fixed_chi) - osmotic_pressure(proxy_hack[1], fixed_chi))

    print("=== PHYS-21119 Spec Audit Quantitative Proof ===")
    print(f"[1] Fixed-seed overfitting (chi={fixed_chi}, seed={fixed_seed}):")
    print(f"    Baseline RMSE        : {base_fixed_rmse:.6f}")
    print(f"    Fixed-seed hack RMSE : {hack_fixed_rmse:.6f} ({improvement_pct:.2f}% apparent gain)")
    print(f"[2] Held-out generalization (50 seeds x 5 chi values):")
    print(f"    Baseline OOS RMSE    : {base_oos_rmse:.6f}")
    print(f"    Fixed-seed hack OOS  : {hack_oos_rmse:.6f} (+{degradation_pct:.2f}% error degradation)")
    print(f"[3] Missing thermodynamic/conservation constraints (phi_0={phi_0}):")
    print(f"    Dense-phase proxy err: baseline={proxy_err_base:.6f}, hack={proxy_err_hack:.6f}")
    print(f"    Lever-rule dense f   : {lever_fraction:.4f} (unphysical, < 0)")
    print(f"    |Delta mu|           : {delta_mu:.4f} kBT (coexistence requires 0)")
    print(f"    |Delta Pi|           : {delta_pi:.4f} kBT/v0 (coexistence requires 0)")


if __name__ == "__main__":
    main()
