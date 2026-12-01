import json
import math
from fractions import Fraction


def audit_spec() -> dict:
    spec = {
        "id": "FORM-21281",
        "title": "On the open problem OQ.782",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
            "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21281",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
    }

    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    stmt_lower = spec["statement"].lower()
    found_math_tokens = [tok for tok in math_tokens if tok in stmt_lower]

    has_pending_verifier = "pending" in spec["verification"]["verifier_repo"]
    uses_disjunctive_criteria = " or " in spec["verification"]["criteria"].lower()
    tier_adapter_mismatch = (
        spec["verification"]["tier"] == "tier1_formal"
        and spec["verification"]["adapter"] == "exact_numeric_verifier"
    )

    return {
        "statement_length_chars": len(spec["statement"]),
        "found_math_tokens": found_math_tokens,
        "has_pending_verifier": has_pending_verifier,
        "uses_disjunctive_criteria": uses_disjunctive_criteria,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "compute_runs_on": spec["verification"]["compute_runs_on"],
    }


def demonstrate_bounded_exact_numeric_false_positive(bound: int = 200_000) -> dict:
    """
    Show that exact integer verification (zero approximation) over a large
    bounded domain achieves a 100% pass rate on a FALSE universal claim.
    Claim tested: for all integers y >= 1, 61 * y^2 + 1 is not a perfect square.
    """
    passed = 0
    for y in range(1, bound + 1):
        val = 61 * y * y + 1
        root = math.isqrt(val)
        if root * root != val:
            passed += 1

    y_star = 226_153_980
    x_star = 1_766_319_049
    lhs = 61 * y_star * y_star + 1
    rhs = x_star * x_star
    assert lhs == rhs

    return {
        "bounded_checks": bound,
        "exact_passes": passed,
        "false_pass_rate": passed / bound,
        "counterexample_y": y_star,
        "counterexample_x": x_star,
        "exact_identity_verified": (lhs == rhs),
    }


def demonstrate_rational_continuum_gap(max_denom: int = 150) -> dict:
    """
    Show that exact rational numeric verification (fractions.Fraction, zero
    approximation) cannot detect counterexamples on R in Geometry & Topology.
    Claim tested: for all x in [1, 2], x^2 - 2 != 0 (no root despite sign change).
    """
    seen = set()
    passed = 0
    for q in range(1, max_denom + 1):
        for p in range(q, 2 * q + 1):
            if math.gcd(p, q) == 1:
                x = Fraction(p, q)
                seen.add(x)
                if x * x - 2 != 0:
                    passed += 1

    f_at_1 = Fraction(1, 1) ** 2 - 2
    f_at_2 = Fraction(2, 1) ** 2 - 2

    return {
        "exact_rational_points_tested": len(seen),
        "exact_rational_passes": passed,
        "rational_pass_rate": passed / len(seen),
        "sign_change_exact": (f_at_1 < 0 < f_at_2),
        "real_root_approx": math.sqrt(2.0),
    }


def main() -> None:
    spec_audit = audit_spec()
    bounded_gap = demonstrate_bounded_exact_numeric_false_positive()
    continuum_gap = demonstrate_rational_continuum_gap()

    report = {
        "problem_id": "FORM-21281",
        "spec_defects": spec_audit,
        "bounded_exact_numeric_soundness_gap": bounded_gap,
        "rational_vs_continuum_soundness_gap": continuum_gap,
    }
    print(json.dumps(report, indent=2))

    assert spec_audit["found_math_tokens"] == []
    assert spec_audit["has_pending_verifier"] is True
    assert spec_audit["uses_disjunctive_criteria"] is True
    assert spec_audit["tier_adapter_mismatch"] is True
    assert bounded_gap["false_pass_rate"] == 1.0
    assert bounded_gap["exact_identity_verified"] is True
    assert continuum_gap["rational_pass_rate"] == 1.0
    assert continuum_gap["sign_change_exact"] is True


if __name__ == "__main__":
    main()
