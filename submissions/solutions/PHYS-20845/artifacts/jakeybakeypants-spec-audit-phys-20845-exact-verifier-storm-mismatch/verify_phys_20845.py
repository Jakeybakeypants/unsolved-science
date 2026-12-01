import math
import json

SPEC = {
    "id": "PHYS-20845",
    "title": "Ionospheric F-Region Storms: Unsolved Problems",
    "subfield": "Plasma Physics",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/phys-20845",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "statement": "Peer-reviewed open frontier (2006, 22 citations) in Physics & Astronomy > Plasma Physics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
}


def thomas_solve(lower, diag, upper, rhs):
    n = len(diag)
    c_prime = [0.0] * n
    d_prime = [0.0] * n
    c_prime[0] = upper[0] / diag[0]
    d_prime[0] = rhs[0] / diag[0]
    for i in range(1, n):
        denom = diag[i] - lower[i] * c_prime[i - 1]
        c_prime[i] = (upper[i] / denom) if i < n - 1 else 0.0
        d_prime[i] = (rhs[i] - lower[i] * d_prime[i - 1]) / denom
    x = [0.0] * n
    x[-1] = d_prime[-1]
    for i in range(n - 2, -1, -1):
        x[i] = d_prime[i] - c_prime[i] * x[i + 1]
    return x


def solve_f2_profile(dz_km=2.5, q_scale=1.0, beta_scale=1.0, wd_ms=0.0):
    z_min = 150.0
    z_max = 600.0
    n = int(round((z_max - z_min) / dz_km)) + 1
    dz = dz_km * 1000.0
    z_km = [z_min + i * dz_km for i in range(n)]

    h_o = 50000.0
    h_p = 2.0 * h_o
    h_beta = 28000.0
    d0 = 2.0e5
    q_max = 5.0e8 * q_scale
    beta_300 = 3.0e-4 * beta_scale

    def d_amb(z):
        return d0 * math.exp((z - 300000.0) / h_o)

    def prod(z):
        zeta = (z - 180000.0) / h_o
        return q_max * math.exp(1.0 - zeta - math.exp(-zeta))

    def loss(z):
        return beta_300 * math.exp(-(z - 300000.0) / h_beta)

    lower = [0.0] * n
    diag = [0.0] * n
    upper = [0.0] * n
    rhs = [0.0] * n

    z0 = z_km[0] * 1000.0
    diag[0] = 1.0
    rhs[0] = prod(z0) / loss(z0)

    for i in range(1, n - 1):
        zi = z_km[i] * 1000.0
        zm = zi - 0.5 * dz
        zp = zi + 0.5 * dz
        dm = d_amb(zm)
        dp = d_amb(zp)
        vm = wd_ms - dm / h_p
        vp = wd_ms - dp / h_p
        vm_pos = vm if vm > 0.0 else 0.0
        vm_neg = vm if vm < 0.0 else 0.0
        vp_pos = vp if vp > 0.0 else 0.0
        vp_neg = vp if vp < 0.0 else 0.0

        lower[i] = -(dm / (dz * dz) + vm_pos / dz)
        upper[i] = -(dp / (dz * dz) - vp_neg / dz)
        diag[i] = (dm + dp) / (dz * dz) + (vp_pos - vm_neg) / dz + loss(zi)
        rhs[i] = prod(zi)

    zn = z_km[-1] * 1000.0
    zm = zn - 0.5 * dz
    dm = d_amb(zm)
    vm = wd_ms - dm / h_p
    vm_pos = vm if vm > 0.0 else 0.0
    vm_neg = vm if vm < 0.0 else 0.0
    lower[-1] = -(dm / (dz * dz) + vm_pos / dz)
    diag[-1] = dm / (dz * dz) - vm_neg / dz + loss(zn)
    rhs[-1] = prod(zn)

    ne = thomas_solve(lower, diag, upper, rhs)
    nm_idx = max(range(n), key=lambda idx: ne[idx])
    nmf2 = ne[nm_idx]
    hmf2 = z_km[nm_idx]
    tec_m2 = 0.0
    for i in range(n - 1):
        tec_m2 += 0.5 * (ne[i] + ne[i + 1]) * dz
    tec_tecu = tec_m2 / 1.0e16
    return {"nmf2": nmf2, "hmf2": hmf2, "tec": tec_tecu, "ne": ne}


def main():
    quiet = solve_f2_profile(dz_km=2.5, q_scale=1.0, beta_scale=1.0, wd_ms=0.0)
    storm_uplift = solve_f2_profile(dz_km=2.5, q_scale=1.0, beta_scale=1.0, wd_ms=25.0)
    target_tec = storm_uplift["tec"]

    lo, hi = 0.01, 2.0
    f_lo = solve_f2_profile(dz_km=2.5, beta_scale=lo, wd_ms=0.0)["tec"] - target_tec
    f_hi = solve_f2_profile(dz_km=2.5, beta_scale=hi, wd_ms=0.0)["tec"] - target_tec
    assert f_lo * f_hi < 0.0, "Bisection failed to bracket target TEC"

    for _ in range(60):
        mid = 0.5 * (lo + hi)
        f_mid = solve_f2_profile(dz_km=2.5, beta_scale=mid, wd_ms=0.0)["tec"] - target_tec
        if f_mid > 0.0:
            lo = mid
        else:
            hi = mid
    beta_star = 0.5 * (lo + hi)
    storm_comp = solve_f2_profile(dz_km=2.5, q_scale=1.0, beta_scale=beta_star, wd_ms=0.0)

    tec_rel_err = abs(storm_comp["tec"] - storm_uplift["tec"]) / storm_uplift["tec"]
    hmf2_diff_km = abs(storm_uplift["hmf2"] - storm_comp["hmf2"])
    nmf2_rel_diff = abs(storm_uplift["nmf2"] - storm_comp["nmf2"]) / storm_uplift["nmf2"]

    ref = solve_f2_profile(dz_km=1.25, wd_ms=25.0)
    coarse = solve_f2_profile(dz_km=10.0, wd_ms=25.0)
    med = solve_f2_profile(dz_km=5.0, wd_ms=25.0)
    disc_err_10 = abs(coarse["tec"] - ref["tec"]) / ref["tec"]
    disc_err_5 = abs(med["tec"] - ref["tec"]) / ref["tec"]

    print("=== PHYS-20845 Spec Audit Repro ===")
    print(f"Spec tier={SPEC['tier']}, adapter={SPEC['adapter']}, repo={SPEC['verifier_repo']}")
    print(f"Quiet baseline: TEC={quiet['tec']:.4f} TECU, hmF2={quiet['hmf2']:.1f} km, NmF2={quiet['nmf2']:.3e} m^-3")
    print(f"Storm B (electrodynamic uplift wd=+25 m/s): TEC={storm_uplift['tec']:.4f} TECU, hmF2={storm_uplift['hmf2']:.1f} km, NmF2={storm_uplift['nmf2']:.3e} m^-3")
    print(f"Storm A (composition beta_scale={beta_star:.6f}, wd=0): TEC={storm_comp['tec']:.4f} TECU, hmF2={storm_comp['hmf2']:.1f} km, NmF2={storm_comp['nmf2']:.3e} m^-3")
    print(f"Observable conflation proof: TEC rel_err={tec_rel_err:.3e}, yet hmF2 differs by {hmf2_diff_km:.1f} km and NmF2 differs by {100.0 * nmf2_rel_diff:.2f}%")
    print(f"Zero-approx contradiction: PDE TEC discretization error vs 1.25 km grid = {100.0 * disc_err_10:.3f}% (10 km), {100.0 * disc_err_5:.3f}% (5 km)")
    print(json.dumps({
        "tec_rel_err": tec_rel_err,
        "hmf2_diff_km": hmf2_diff_km,
        "nmf2_rel_diff": nmf2_rel_diff,
        "disc_err_10km": disc_err_10,
        "disc_err_5km": disc_err_5,
        "matched_beta_scale": beta_star,
    }))


if __name__ == "__main__":
    main()
