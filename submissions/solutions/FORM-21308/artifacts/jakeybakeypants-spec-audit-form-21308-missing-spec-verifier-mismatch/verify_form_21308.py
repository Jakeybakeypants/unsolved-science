import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21308",
    "title": "On the open problem OQ. 578",
    "subfield": "Geometry & Topology",
    "publication_year": 2001,
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21308",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "manifold"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    ver = spec["verification"]
    return {
        "statement_chars": len(stmt),
        "math_predicate_hits": math_token_hits,
        "verifier_pending": ver["verifier_repo"].startswith("verifiers/pending/"),
        "local_execution": ver["compute_runs_on"] == "contributor_local",
        "has_formal_or_numeric_bypass": (
            ver["tier"] == "tier1_formal"
            and ver["adapter"] == "exact_numeric_verifier"
            and " or " in ver["criteria"].lower()
        ),
    }


def moser_circle_regions(n: int) -> int:
    return math.comb(n, 4) + math.comb(n, 2) + 1


def demonstrate_bounded_exact_bypass() -> dict:
    # Because statement has 0 predicates and criteria permits exact numeric
    # verification in place of a formal proof, finite exact integer checks can
    # pass 100% on false universal geometric conjectures (e.g., Moser circle).
    bounded_matches = 0
    for n in range(1, 6):
        exact_val = Fraction(moser_circle_regions(n), 1)
        false_formula = Fraction(2 ** (n - 1), 1)
        if exact_val == false_formula:
            bounded_matches += 1

    n_fail = 6
    actual_6 = moser_circle_regions(n_fail)
    false_6 = 2 ** (n_fail - 1)
    return {
        "bounded_range_max_n": 5,
        "bounded_exact_pass_rate": bounded_matches / 5.0,
        "counterexample_n": n_fail,
        "actual_regions": actual_6,
        "false_formula_regions": false_6,
        "abs_discrepancy": abs(actual_6 - false_6),
    }


def demonstrate_float_vs_exact_ambiguity() -> dict:
    # Criteria demands "exact algebraic/numeric verification with zero approximation"
    # without mandating rational/symbolic types over IEEE-754 float64.
    delta_exact = Fraction(1, 2**53)
    x_exact = Fraction(1, 1) + delta_exact
    y_exact = Fraction(1, 1)

    x_float = 1.0 + (2.0**-53)
    y_float = 1.0

    return {
        "float64_equal": x_float == y_float,
        "exact_rational_equal": x_exact == y_exact,
        "true_nonzero_gap": float(x_exact - y_exact),
    }


def main() -> None:
    spec_audit = audit_spec_completeness(SPEC)
    bounded = demonstrate_bounded_exact_bypass()
    precision = demonstrate_float_vs_exact_ambiguity()

    print("=== FORM-21308 Spec Audit Verification ===")
    print(f"Statement length (chars): {spec_audit['statement_chars']}")
    print(f"Mathematical predicate hits in statement: {spec_audit['math_predicate_hits']}")
    print(f"Verifier repo pending: {spec_audit['verifier_pending']} ({SPEC['verification']['verifier_repo']})")
    print(f"Compute runs locally: {spec_audit['local_execution']} ({SPEC['verification']['compute_runs_on']})")
    print(f"Tier1 formal / exact_numeric OR-bypass present: {spec_audit['has_formal_or_numeric_bypass']}")
    print()
    print("--- Quantitative Loophole 1: Finite Exact-Numeric Bypass vs Universal Proof ---")
    print(
        f"Moser circle false claim R(n)=2^(n-1) exact pass rate on n in [1, {bounded['bounded_range_max_n']}]: "
        f"{bounded['bounded_exact_pass_rate'] * 100:.1f}%"
    )
    print(
        f"Counterexample at n={bounded['counterexample_n']}: actual={bounded['actual_regions']}, "
        f"claimed={bounded['false_formula_regions']}, gap={bounded['abs_discrepancy']}"
    )
    print()
    print("--- Quantitative Loophole 2: Unspecified Numeric Representation ---")
    print(f"IEEE-754 float64 (1.0 + 2^-53 == 1.0): {precision['float64_equal']}")
    print(f"Exact Fraction    (1 + 2^-53 == 1):     {precision['exact_rational_equal']}")
    print(f"Silent exact discrepancy masked by float64: {precision['true_nonzero_gap']:.3e}")


if __name__ == "__main__":
    main()
