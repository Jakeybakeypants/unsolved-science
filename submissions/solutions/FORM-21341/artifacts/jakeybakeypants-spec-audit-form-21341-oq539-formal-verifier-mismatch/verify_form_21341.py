import math
import time
from fractions import Fraction

SPEC = {
    "id": "FORM-21341",
    "title": "On the open problem OQ. 539",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21341",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "proof"]
    present_math_tokens = sum(1 for tok in math_tokens if tok in stmt.lower())
    return {
        "statement_chars": len(stmt),
        "math_predicate_tokens_in_statement": present_math_tokens,
        "tier_adapter_mismatch": (
            spec["tier"] == "tier1_formal"
            and spec["adapter"] != "lean4_verifier"
        ),
        "has_disjunctive_bypass_in_criteria": " or " in spec["criteria"].lower(),
        "verifier_is_pending": "pending/" in spec["verifier_repo"],
    }


def demo_quantifier_collapse_bypass(limit_d: int = 300) -> dict:
    """
    Demonstrates why accepting 'exact algebraic/numeric verification' in place
    of a Lean 4 / Coq formal proof (tier1_formal bypass) fails:
    Tests the false universal claim: for all integers 1 <= a <= b <= c < d,
    a^4 + b^4 + c^4 != d^4.
    """
    t0 = time.perf_counter()
    p4 = [i ** 4 for i in range(limit_d + 1)]
    ab_min_b = {}
    for a in range(1, limit_d + 1):
        p4_a = p4[a]
        for b in range(a, limit_d + 1):
            s = p4_a + p4[b]
            if s not in ab_min_b or b < ab_min_b[s]:
                ab_min_b[s] = b

    checked_quadruples = 0
    finite_counterexamples = 0
    for d in range(2, limit_d + 1):
        p4_d = p4[d]
        for c in range(1, d):
            checked_quadruples += c * (c + 1) // 2
            diff = p4_d - p4[c]
            if diff in ab_min_b and ab_min_b[diff] <= c:
                finite_counterexamples += 1

    a0, b0, c0, d0 = 95800, 217519, 414560, 422481
    counterexample_holds = (a0 ** 4 + b0 ** 4 + c0 ** 4 == d0 ** 4)
    elapsed = time.perf_counter() - t0
    return {
        "limit_d": limit_d,
        "checked_quadruples": checked_quadruples,
        "finite_counterexamples": finite_counterexamples,
        "finite_pass_rate_pct": 100.0 * (1.0 - finite_counterexamples / checked_quadruples),
        "true_counterexample": (a0, b0, c0, d0),
        "counterexample_exact_match": counterexample_holds,
        "elapsed_sec": elapsed,
    }


def demo_zero_approximation_tension() -> dict:
    """
    Shows that 'exact numeric verification with zero approximation' breaks on
    standard floating-point geometry checks and rational approximations of pi.
    """
    ieee_sqrt2_error = abs((math.sqrt(2.0)) ** 2 - 2.0)
    rational_pi_error = float(abs(Fraction(355, 113) - Fraction(math.pi)))
    return {
        "ieee754_sqrt2_sq_minus_2": ieee_sqrt2_error,
        "milu_355_113_pi_error": rational_pi_error,
    }


if __name__ == "__main__":
    spec_report = audit_spec_completeness(SPEC)
    bypass_report = demo_quantifier_collapse_bypass(limit_d=300)
    precision_report = demo_zero_approximation_tension()

    print("=== FORM-21341 Spec Audit Repro ===")
    print(f"Statement length: {spec_report['statement_chars']} chars")
    print(f"Math predicate tokens in statement: {spec_report['math_predicate_tokens_in_statement']}")
    print(f"Tier/adapter mismatch (tier1_formal vs exact_numeric_verifier): {spec_report['tier_adapter_mismatch']}")
    print(f"Disjunctive proof-bypass ('or' in criteria): {spec_report['has_disjunctive_bypass_in_criteria']}")
    print(f"Pending/missing verifier: {spec_report['verifier_is_pending']}")
    print()
    print("--- Quantifier-Collapse Exploit (Exact Integer Arithmetic) ---")
    print(
        f"Exhaustive exact checks (1 <= a <= b <= c < d <= {bypass_report['limit_d']}): "
        f"{bypass_report['checked_quadruples']:,} quadruples"
    )
    print(
        f"Exact pass rate on FALSE universal conjecture: "
        f"{bypass_report['finite_pass_rate_pct']:.6f}% "
        f"({bypass_report['finite_counterexamples']} counterexamples found, "
        f"{bypass_report['elapsed_sec']:.3f}s)"
    )
    print(
        f"True counterexample {bypass_report['true_counterexample']} satisfies exact equality: "
        f"{bypass_report['counterexample_exact_match']}"
    )
    print()
    print("--- Zero-Approximation Ambiguity for Geometric Constants ---")
    print(f"IEEE-754 |(sqrt(2))^2 - 2| = {precision_report['ieee754_sqrt2_sq_minus_2']:.3e} (non-zero)")
    print(f"Rational |355/113 - pi|    = {precision_report['milu_355_113_pi_error']:.3e} (non-zero)")
