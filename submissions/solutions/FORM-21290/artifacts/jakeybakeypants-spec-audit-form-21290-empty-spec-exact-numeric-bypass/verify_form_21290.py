import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21290",
    "title": "On the open problem OQ.803",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
        "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21290",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "agent_prompt_hint": (
        "Read source paper (https://openalex.org/W2416170940) for FORM-21290 "
        "(Geometry & Topology), extract a loophole-free verifiable problem "
        "statement (exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


def audit_spec_completeness() -> dict:
    stmt = SPEC["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "prove", "OQ.803"]
    token_hits = sum(1 for tok in math_tokens if tok in stmt)
    is_pending = SPEC["verification"]["verifier_repo"].startswith("verifiers/pending/")
    self_authored = "extract a loophole-free verifiable problem statement" in SPEC["agent_prompt_hint"]
    return {
        "statement_len": len(stmt),
        "math_predicate_tokens_in_statement": token_hits,
        "pending_verifier": is_pending,
        "self_authored_target_hint": self_authored,
    }


def demonstrate_universal_quantifier_bypass() -> dict:
    """Show exact_numeric_verifier passes 100% on bounded checks for a false geometry conjecture."""
    # Moser's circle problem (Geometry & Topology): exact regions R(n) vs false conjecture 2^(n-1).
    bounded_matches = 0
    bounded_limit = 5
    for n in range(1, bounded_limit + 1):
        r_n = math.comb(n, 4) + math.comb(n, 2) + 1
        f_n = 2 ** (n - 1)
        if r_n == f_n:
            bounded_matches += 1

    r_6 = math.comb(6, 4) + math.comb(6, 2) + 1
    f_6 = 2 ** 5
    r_15 = math.comb(15, 4) + math.comb(15, 2) + 1
    f_15 = 2 ** 14
    rel_err_15 = abs(f_15 - r_15) / r_15
    return {
        "bounded_checks_passed": bounded_matches,
        "bounded_checks_total": bounded_limit,
        "bounded_pass_rate": bounded_matches / bounded_limit,
        "counterexample_n6_exact": r_6,
        "counterexample_n6_conjecture": f_6,
        "n15_relative_error": rel_err_15,
    }


def demonstrate_zero_approximation_ambiguity() -> dict:
    """Show float64 false exact equality and rational unrepresentability of geometry irrationals."""
    eps = 2.0 ** -53
    float_spurious_zero = ((1.0 + eps) - 1.0) == 0.0
    frac_exact_zero = (Fraction(1, 1) + Fraction(1, 2 ** 53) - Fraction(1, 1)) == 0

    sqrt2_approx = Fraction(math.sqrt(2))
    sqrt2_sq_error = abs(float(sqrt2_approx * sqrt2_approx - 2))
    pi_convergent_error = abs(float(Fraction(355, 113)) - math.pi)
    return {
        "float64_false_exact_equality": float_spurious_zero,
        "fraction_exact_equality": frac_exact_zero,
        "sqrt2_rational_sq_error": sqrt2_sq_error,
        "pi_355_113_error": pi_convergent_error,
    }


def main() -> None:
    completeness = audit_spec_completeness()
    bypass = demonstrate_universal_quantifier_bypass()
    precision = demonstrate_zero_approximation_ambiguity()

    print("=== FORM-21290 Spec Audit Quantitative Proof ===")
    print("[1] Spec Completeness & Verifier Availability:")
    print(f"    statement_len={completeness['statement_len']}, math_predicate_tokens={completeness['math_predicate_tokens_in_statement']}")
    print(f"    pending_verifier={completeness['pending_verifier']}, self_authored_target_hint={completeness['self_authored_target_hint']}")
    print("[2] Tier1-Formal vs exact_numeric_verifier Universal-Quantifier Bypass (Geometry & Topology):")
    print(
        f"    Moser circle false conjecture 2^(n-1): "
        f"{bypass['bounded_checks_passed']}/{bypass['bounded_checks_total']} "
        f"({bypass['bounded_pass_rate'] * 100:.1f}%) exact checks pass for n in 1..5"
    )
    print(
        f"    First counterexample at n=6: exact={bypass['counterexample_n6_exact']} vs "
        f"conjecture={bypass['counterexample_n6_conjecture']}; n=15 relative_error={bypass['n15_relative_error'] * 100:.2f}%"
    )
    print("[3] 'Exact Numeric Verification with Zero Approximation' Ambiguity:")
    print(
        f"    (1 + 2^-53) - 1 == 0 in float64: {precision['float64_false_exact_equality']} "
        f"(vs Fraction: {precision['fraction_exact_equality']})"
    )
    print(
        f"    Rational representation error for sqrt(2)^2 - 2: {precision['sqrt2_rational_sq_error']:.3e}; "
        f"pi convergent (355/113) error: {precision['pi_355_113_error']:.3e}"
    )


if __name__ == "__main__":
    main()
