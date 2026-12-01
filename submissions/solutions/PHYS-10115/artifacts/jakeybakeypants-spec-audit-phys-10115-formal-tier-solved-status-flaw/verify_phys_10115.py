from fractions import Fraction
import math


def audit_phys_10115() -> None:
    spec = {
        "id": "PHYS-10115",
        "title": "Missing baryon problem (1998-2017)",
        "status": "open",
        "statement": (
            "proclaimed solved in October 2017, with the missing baryons "
            "located in hot intergalactic gas."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    print("=== PHYS-10115 Spec Audit Verification ===")

    # 1. Statement & status contradiction check
    is_fragment = spec["statement"][0].islower()
    claims_solved = "proclaimed solved" in spec["statement"].lower()
    status_open = spec["status"] == "open"
    print(f"[1] Status contradiction: status={spec['status']!r}, claims_solved={claims_solved}, fragment={is_fragment}")
    print(f"    Statement length: {len(spec['statement'])} chars; defines 0 observables, 0 datasets, 0 tolerances.")

    # 2. Reward-hacking exploit under tier1_formal + exact_numeric_verifier
    # Without bound observational datasets or uncertainty models, any arbitrary
    # algebraic partition satisfies zero-approximation exactness.
    omega_b_target = Fraction(493, 10000)  # 0.0493
    hacked_scenarios = [
        ("Plausible partition", Fraction(300, 10000)),
        ("Unphysical 99.8% WHIM", Fraction(1, 10000)),
        ("Negative WHIM absurdity", Fraction(800, 10000)),
    ]
    print("\n[2] Exact-algebra tautology exploit (zero-approximation verifier):")
    for label, known_frac in hacked_scenarios:
        whim_frac = omega_b_target - known_frac
        residual = (known_frac + whim_frac) - omega_b_target
        passes_exact = (residual == Fraction(0, 1))
        print(
            f"    {label:26s} | known={float(known_frac):.4f}, "
            f"WHIM={float(whim_frac):.4f} | exact_residual={residual} | passes_exact={passes_exact}"
        )

    # 3. Empirical reality vs exact_numeric_verifier mismatch
    # Planck CMB Omega_b = 0.0493 +/- 0.0009 (from Omega_b*h^2=0.02237, h=0.6736)
    cmb_val, cmb_err = 0.0493, 0.0009
    # Pre-2017 visible/warm inventory (~61% of baryons)
    pre2017_val, pre2017_err = 0.0300, 0.0040
    # Post-2017 tSZ + FRB WHIM component
    whim_obs_val, whim_obs_err = 0.0190, 0.0060

    pre_deficit = cmb_val - pre2017_val
    pre_sigma = math.hypot(cmb_err, pre2017_err)
    pre_tension = abs(pre_deficit) / pre_sigma

    post_total = pre2017_val + whim_obs_val
    post_err = math.hypot(pre2017_err, whim_obs_err)
    post_residual = post_total - cmb_val
    post_sigma = math.hypot(cmb_err, post_err)
    post_tension = abs(post_residual) / post_sigma

    print("\n[3] Empirical observational budget vs exact_numeric_verifier:")
    print(
        f"    Pre-2017 census : {pre2017_val:.4f} +/- {pre2017_err:.4f} vs CMB {cmb_val:.4f} +/- {cmb_err:.4f} "
        f"-> deficit={pre_deficit:+.4f} ({pre_tension:.2f} sigma)"
    )
    print(
        f"    Post-2017 census: {post_total:.4f} +/- {post_err:.4f} vs CMB {cmb_val:.4f} +/- {cmb_err:.4f} "
        f"-> residual={post_residual:+.4f} ({post_tension:.2f} sigma)"
    )
    print(
        f"    Exact-verifier pass on real empirical closure (|residual| == 0): "
        f"{post_residual == 0.0}"
    )

    assert status_open and claims_solved and is_fragment
    assert post_tension < 1.0 and post_residual != 0.0
    print("\nCONCLUSION: Verified severe spec flaws (already-solved fragment + tier1_formal/exact_numeric_verifier mismatch).")


if __name__ == "__main__":
    audit_phys_10115()
