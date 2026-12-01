from fractions import Fraction
import json
import math


def critical_sobolev_exponent(n: int) -> Fraction:
    return Fraction(2 * n, n - 2)


def best_sobolev_constant_s(n: int) -> float:
    # S_N = pi * N * (N - 2) * (Gamma(N / 2) / Gamma(N)) ** (2 / N)
    ratio = math.gamma(n / 2.0) / math.gamma(float(n))
    return math.pi * n * (n - 2) * (ratio ** (2.0 / n))


def talenti_bubble_3d(r: float, eps: float) -> float:
    return ((3.0 * eps * eps) ** 0.25) / math.sqrt(eps * eps + r * r)


def bubble_h1_energy_unit_ball(eps: float) -> float:
    theta1 = math.atan(1.0 / eps)
    integral_sin4 = (
        (3.0 * theta1) / 8.0
        - math.sin(2.0 * theta1) / 4.0
        + math.sin(4.0 * theta1) / 32.0
    )
    return 4.0 * math.pi * math.sqrt(3.0) * integral_sin4


def main() -> None:
    spec = {
        "id": "FORM-21257",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21257",
        "statement": "Peer-reviewed open frontier (2007, 0 citations) in Mathematics > Analysis & PDEs.",
    }

    print("=== FORM-21257 Spec Audit Quantitative Repro ===")
    print(f"Verifier repo status: {spec['verifier_repo']} (unimplemented)")

    # 1. Exact numeric verification impossibility for 2* = 2N/(N-2) and S_N
    print("\n[1] Exact vs IEEE-754 float mismatch for critical Sobolev exponent 2*:")
    for n in (3, 4, 5, 6, 7):
        exact_exp = critical_sobolev_exponent(n)
        float_exp = (2 * n) / (n - 2)
        float_as_frac = Fraction(float_exp)
        err = abs(float_as_frac - exact_exp)
        s_n = best_sobolev_constant_s(n)
        print(
            f"  N={n}: exact 2*={exact_exp}, float_err={float(err):.3e}, "
            f"S_N={s_n:.12f} (transcendental in pi)"
        )

    exp_n5 = critical_sobolev_exponent(5)
    err_n5 = abs(Fraction((2 * 5) / (5 - 2)) - exp_n5)
    assert err_n5 > 0, "Expected nonzero IEEE-754 rounding error for N=5 (2*=10/3)"

    # 2. Pohozaev non-existence vs discrete residual gaming on B_1 in R^3
    # On star-shaped B_1(0), -Delta u = u^5 with u|_{dB_1}=0 has ONLY u = 0.
    # Yet boundary-exact Talenti bubbles u_tilde(r) = U_eps(r) - U_eps(1) vanish
    # identically on dB_1 and drive pointwise residuals on r >= 0.05 toward 0
    # while keeping H^1 energy bounded away from 0 near S_3^(3/2).
    s3_energy_limit = (3.0 * math.sqrt(3.0) * (math.pi ** 2)) / 4.0
    print("\n[2] Concentration & Pohozaev bypass on B_1 in R^3 (u|_{dB_1} = 0):")
    print(f"  Theoretical S_3^(3/2) bubble energy limit: {s3_energy_limit:.6f}")

    radii = [0.05, 0.1, 0.25, 0.5, 0.9]
    last_max_res = None
    for eps in (1e-1, 1e-2, 1e-3, 1e-4):
        u_bdry = talenti_bubble_3d(1.0, eps)
        residuals = []
        for r in radii:
            u_full = talenti_bubble_3d(r, eps)
            u_tilde = u_full - u_bdry
            # -Delta(u_tilde) = -Delta(u_full) = u_full^5
            res = abs((u_full ** 5) - (u_tilde ** 5))
            residuals.append(res)
        max_res = max(residuals)
        h1_energy = bubble_h1_energy_unit_ball(eps)
        u_peak = talenti_bubble_3d(0.0, eps) - u_bdry
        print(
            f"  eps={eps:.0e}: u_tilde(1)=0.0, u_tilde(0)={u_peak:8.3f}, "
            f"max_res(r>=0.05)={max_res:.3e}, H1_energy={h1_energy:.6f}"
        )
        last_max_res = max_res

    assert last_max_res is not None and last_max_res < 1e-3
    summary = {
        "n5_float_rounding_error": float(err_n5),
        "s3_bubble_energy_limit": round(s3_energy_limit, 6),
        "eps_1e4_max_residual_r_ge_0_05": last_max_res,
        "loophole_confirmed": True,
    }
    print("\n[3] Summary JSON:", json.dumps(summary))


if __name__ == "__main__":
    main()
