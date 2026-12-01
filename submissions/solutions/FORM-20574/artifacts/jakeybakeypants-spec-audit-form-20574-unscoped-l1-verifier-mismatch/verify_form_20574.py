import json
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-20574",
    "title": "Some open problems on the classical function space $L_1$",
    "statement": (
        "Peer-reviewed open frontier (2005, 3 citations) in Mathematics > "
        "Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20574",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_completeness(spec):
    stmt = spec["statement"]
    ver = spec["verification"]
    math_tokens = ["L_1", "L1", "measure", "Banach", "integral", "norm", "forall", "exists"]
    found_math = [tok for tok in math_tokens if tok in stmt]
    is_pending = "pending" in ver["verifier_repo"]
    has_or_bypass = " or " in ver["criteria"].lower()
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal" and ver["adapter"] == "exact_numeric_verifier"
    )
    return {
        "statement_chars": len(stmt),
        "math_tokens_in_statement": len(found_math),
        "is_pending_verifier": is_pending,
        "has_or_bypass_in_criteria": has_or_bypass,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "runs_locally": ver["compute_runs_on"] == "contributor_local",
    }


def finite_l1_exact_rational_trivial_pass(dimensions=(4, 16, 64)):
    """Demonstrates that exact_numeric_verifier passes trivial rational l1^n checks."""
    results = []
    for n in dimensions:
        f = [Fraction((-1) ** i, i + 1) for i in range(n)]
        g = [Fraction(1, (i + 2) * 3) for i in range(n)]
        norm_f = sum(abs(x) for x in f)
        norm_g = sum(abs(x) for x in g)
        norm_sum = sum(abs(a + b) for a, b in zip(f, g))
        deficit = (norm_f + norm_g) - norm_sum
        # Exact rational convex decomposition into 2n signed unit basis vectors
        # In finite l_1^n, every unit vector is an exact convex combination of 2n extreme points.
        unit_f = [x / norm_f for x in f]
        reconstructed = [Fraction(0)] * n
        weights_sum = Fraction(0)
        for idx, coeff in enumerate(unit_f):
            w = abs(coeff)
            sign = 1 if coeff >= 0 else -1
            weights_sum += w
            reconstructed[idx] += w * sign
        recon_error = sum(abs(a - b) for a, b in zip(unit_f, reconstructed))
        results.append(
            {
                "n": n,
                "extreme_point_count": 2 * n,
                "triangle_deficit_exact": str(deficit),
                "convex_weights_sum": str(weights_sum),
                "reconstruction_error": str(recon_error),
            }
        )
    return results


def l1_unit_interval_no_extreme_points_witness():
    """Exact rational witness that B_{L_1([0,1])} has zero extreme points."""
    # Step function f(t) = 1/2 on [0, 1/2) and 3/2 on [1/2, 1].
    # Partition intervals: I1 = [0, 1/2), I2 = [1/2, 2/3), I3 = [2/3, 1].
    lengths = [Fraction(1, 2), Fraction(1, 6), Fraction(1, 3)]
    f_vals = [Fraction(1, 2), Fraction(3, 2), Fraction(3, 2)]
    norm_f = sum(abs(v) * w for v, w in zip(f_vals, lengths))

    # Split at c = 2/3 where integral_[0, c] |f| = 1/2.
    g_vals = [2 * f_vals[0], 2 * f_vals[1], Fraction(0)]
    h_vals = [Fraction(0), Fraction(0), 2 * f_vals[2]]

    norm_g = sum(abs(v) * w for v, w in zip(g_vals, lengths))
    norm_h = sum(abs(v) * w for v, w in zip(h_vals, lengths))
    midpoint_err = sum(
        abs(Fraction(1, 2) * (gv + hv) - fv) * w
        for gv, hv, fv, w in zip(g_vals, h_vals, f_vals, lengths)
    )
    dist_gh = sum(abs(gv - hv) * w for gv, hv, w in zip(g_vals, h_vals, lengths))
    return {
        "norm_f": str(norm_f),
        "norm_g": str(norm_g),
        "norm_h": str(norm_h),
        "midpoint_error": str(midpoint_err),
        "distance_g_to_h": str(dist_gh),
    }


def rademacher_projection_norm_explicit(k):
    """Exact L1->L1 operator norm of the projection onto the first k Rademacher functions."""
    n_pts = 1 << k
    # For unit basis spike on interval 0, projection values across t in 0..(2^k - 1)
    # are sum_{j=0}^{k-1} r_j(0) r_j(t). Since r_j(0) = +1, this is sum_{j=0}^{k-1} r_j(t).
    total = Fraction(0)
    for t in range(n_pts):
        dot = 0
        for j in range(k):
            bit = (t >> j) & 1
            dot += 1 if bit == 0 else -1
        total += abs(dot)
    return total / n_pts


def rademacher_projection_norm_binomial(k):
    """Exact rational formula (1 / 2^k) * sum_{s=0}^k C(k, s) * |2s - k|."""
    total = 0
    for s in range(k + 1):
        total += math.comb(k, s) * abs(2 * s - k)
    return Fraction(total, 1 << k)


def main():
    audit = audit_spec_completeness(SPEC)
    finite_checks = finite_l1_exact_rational_trivial_pass()
    l1_witness = l1_unit_interval_no_extreme_points_witness()

    print("=== FORM-20574 Spec Audit Quantitative Repro ===")
    print("1. Spec Completeness & Verifier Integrity:")
    print(json.dumps(audit, indent=2))

    print("\n2. Finite l1^n Exact Rational Checks (trivial pass under exact_numeric_verifier):")
    for row in finite_checks:
        print(
            f"   n={row['n']:2d}: ext_points={row['extreme_point_count']:3d}, "
            f"recon_err={row['reconstruction_error']}, triangle_deficit={row['triangle_deficit_exact']}"
        )

    print("\n3. Infinite-Dimensional L1([0,1]) Extreme-Point Inversion:")
    print(
        f"   L1([0,1]) step witness: ||f||_1={l1_witness['norm_f']}, "
        f"||g||_1={l1_witness['norm_g']}, ||h||_1={l1_witness['norm_h']}, "
        f"||0.5*(g+h)-f||_1={l1_witness['midpoint_error']}, ||g-h||_1={l1_witness['distance_g_to_h']}"
    )
    print("   Finite l1^n has 2n extreme points (diverges to +inf), whereas L1([0,1]) has 0.")

    print("\n4. Rademacher Projection Operator Norm ||P_k||_{L1->L1} Divergence:")
    for k in range(1, 7):
        explicit_val = rademacher_projection_norm_explicit(k)
        binom_val = rademacher_projection_norm_binomial(k)
        assert explicit_val == binom_val
    for k in (1, 2, 4, 6, 8, 12, 16):
        val = rademacher_projection_norm_binomial(k)
        asymp = math.sqrt(2.0 * k / math.pi)
        ratio = float(val) / asymp
        print(
            f"   k={k:2d} (N=2^k={1 << k:5d}): exact ||P_k||_1 = {str(val):>10s} "
            f"({float(val):.6f}), sqrt(2k/pi)={asymp:.6f}, ratio={ratio:.4f}"
        )
    print(
        "   Conclusion: exact_numeric_verifier sees a finite rational norm at every fixed N, "
        "missing unbounded divergence (uncomplemented l2 span in L1([0,1]))."
    )


if __name__ == "__main__":
    main()
