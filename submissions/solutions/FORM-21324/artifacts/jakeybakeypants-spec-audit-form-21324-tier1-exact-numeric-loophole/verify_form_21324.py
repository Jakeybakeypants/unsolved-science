import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21324",
    "title": "On the open problem OQ. 450",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "spec_audit": "community_audit_needed",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21324",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2001, 0 citations)",
            "url": "https://openalex.org/W2005616258",
        }
    ],
}


def audit_spec_completeness(spec: dict) -> dict:
    statement = spec["statement"]
    math_tokens = [
        "forall",
        "exists",
        "prove",
        "show that",
        "let ",
        "such that",
        "if and only if",
        "=",
        "<",
        ">",
        "oq. 450",
    ]
    found_tokens = [tok for tok in math_tokens if tok in statement.lower()]
    ver = spec["verification"]
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
    )
    disjunctive_bypass = " or " in ver["criteria"].lower()
    pending_verifier = "pending" in ver["verifier_repo"].lower()
    return {
        "statement_chars": len(statement),
        "math_predicate_tokens_found": found_tokens,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "disjunctive_bypass": disjunctive_bypass,
        "pending_verifier": pending_verifier,
    }


def check_bounded_exact_numeric_soundness() -> dict:
    """
    Demonstrate that 'exact numeric verification with zero approximation'
    cannot establish universal mathematical claims in tier1_formal:
    F(x, y) = (x^2 - 2*y^2)^2 - 1e-8 * y^4 >= 0 on R^2 \\ {(0, 0)}
    passes 100% of exact rational checks for y=1, x=p/q with 1 <= q <= 99,
    -200 <= p <= 200 (39,699 exact checks), yet fails at x=239/169, y=1
    and at the irrational witness x=sqrt(2), y=1.
    """
    scale = 10**8
    checked = 0
    passed = 0
    for q in range(1, 100):
        q4 = q**4
        for p in range(-200, 201):
            checked += 1
            numer = scale * (p * p - 2 * q * q) ** 2 - q4
            if numer >= 0:
                passed += 1

    sample_frac = (Fraction(140, 99) ** 2 - 2) ** 2 - Fraction(1, scale)
    counterexample_frac = (Fraction(239, 169) ** 2 - 2) ** 2 - Fraction(1, scale)
    return {
        "checked_exact_rational_points": checked,
        "passed_exact_rational_points": passed,
        "pass_rate_pct": 100.0 * passed / checked,
        "sample_140_99_positive": sample_frac > 0,
        "counterexample_239_169_exact_numer": counterexample_frac.numerator,
        "counterexample_239_169_negative": counterexample_frac < 0,
    }


def check_zero_approx_geometry_failure() -> dict:
    """
    Demonstrate that standard numeric evaluation (IEEE-754 float64 or finite-bit
    rational conversion) violates 'zero approximation' on elementary Euclidean
    geometry identities involving irrational lengths.
    """
    float_pythag_residual = (math.sqrt(2.0) ** 2) - 2.0
    frac_from_float = (Fraction(math.sqrt(2.0)) ** 2) - 2
    return {
        "float_sqrt2_sq_minus_2": float_pythag_residual,
        "float_passes_zero_approx": (float_pythag_residual == 0.0),
        "rational_from_float_passes_zero_approx": (frac_from_float == 0),
    }


def main() -> None:
    spec_report = audit_spec_completeness(SPEC)
    soundness_report = check_bounded_exact_numeric_soundness()
    geom_report = check_zero_approx_geometry_failure()

    print("=== FORM-21324 Spec Audit Quantitative Repro ===")
    print(f"1. Statement length: {spec_report['statement_chars']} chars")
    print(f"   Math predicate tokens in statement: {spec_report['math_predicate_tokens_found']}")
    print(f"   Tier/Adapter mismatch (tier1_formal vs exact_numeric_verifier): {spec_report['tier_adapter_mismatch']}")
    print(f"   Disjunctive criteria bypass ('formal proof OR exact numeric'): {spec_report['disjunctive_bypass']}")
    print(f"   Pending verifier repo: {spec_report['pending_verifier']}")
    print(
        f"2. Finite exact-numeric soundness gap: {soundness_report['passed_exact_rational_points']}/"
        f"{soundness_report['checked_exact_rational_points']} ({soundness_report['pass_rate_pct']:.2f}%) "
        f"exact rational points pass a FALSE universal inequality"
    )
    print(
        f"   Rational counterexample (239/169, 1) < 0: {soundness_report['counterexample_239_169_negative']} "
        f"(exact Fraction numerator={soundness_report['counterexample_239_169_exact_numer']})"
    )
    print(
        f"3. Zero-approximation contradiction on irrational geometry: "
        f"float64 sqrt(2)^2 - 2 = {geom_report['float_sqrt2_sq_minus_2']:.3e} "
        f"(passes zero-approx={geom_report['float_passes_zero_approx']}); "
        f"Fraction(float64) exact={geom_report['rational_from_float_passes_zero_approx']}"
    )

    assert len(spec_report["math_predicate_tokens_found"]) == 0
    assert spec_report["tier_adapter_mismatch"] is True
    assert spec_report["disjunctive_bypass"] is True
    assert spec_report["pending_verifier"] is True
    assert soundness_report["passed_exact_rational_points"] == 39699
    assert soundness_report["counterexample_239_169_negative"] is True
    assert geom_report["float_passes_zero_approx"] is False
    assert geom_report["rational_from_float_passes_zero_approx"] is False
    print("ALL ASSERTIONS PASSED: Specification loopholes confirmed.")


if __name__ == "__main__":
    main()
