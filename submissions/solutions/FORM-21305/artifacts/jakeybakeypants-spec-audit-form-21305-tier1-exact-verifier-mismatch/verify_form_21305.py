import json
import math
from fractions import Fraction


def audit_spec_structure() -> dict:
    spec = {
        "id": "FORM-21305",
        "title": "On the open problem OQ. 669",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
            "Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21305",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
        },
    }
    stmt = spec["statement"]
    crit = spec["verification"]["criteria"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    return {
        "statement_len": len(stmt),
        "math_predicate_tokens_in_statement": math_token_hits,
        "verifier_is_pending": "/pending/" in spec["verification"]["verifier_repo"],
        "tier_adapter_mismatch": (
            spec["verification"]["tier"] == "tier1_formal"
            and spec["verification"]["adapter"] == "exact_numeric_verifier"
        ),
        "disjunctive_bypass_in_criteria": " or " in crit.lower(),
    }


def demo_rational_grid_blindness(max_q: int = 120) -> dict:
    """
    Universal claim over R: for all x in R, f(x) = (x^2 - 2)^2 > 0.
    Exact rational verifier (Fraction) tests all reduced p/q in [0, 2] with q <= max_q.
    """
    tested = 0
    passed = 0
    min_val = None
    best_x = None
    for q in range(1, max_q + 1):
        for p in range(0, 2 * q + 1):
            if math.gcd(p, q) != 1:
                continue
            x = Fraction(p, q)
            val = (x * x - 2) ** 2
            tested += 1
            if val > 0:
                passed += 1
            if min_val is None or val < min_val:
                min_val = val
                best_x = x
    return {
        "rationals_tested": tested,
        "rationals_passed": passed,
        "pass_rate": passed / tested,
        "min_exact_value_over_rationals": str(min_val),
        "min_float_value_over_rationals": float(min_val),
        "closest_rational": str(best_x),
        "true_universal_counterexample": "x = sqrt(2), where (x^2 - 2)^2 = 0",
    }


def demo_small_n_moser_circle() -> dict:
    """
    Geometric claim: n points on a circle yield 2^(n-1) chord regions.
    True count is C(n, 4) + C(n, 2) + 1.
    """
    exact_matches = 0
    first_failure = None
    rows = []
    for n in range(1, 21):
        conjectured = 2 ** (n - 1)
        actual = math.comb(n, 4) + math.comb(n, 2) + 1
        err = abs(conjectured - actual)
        if err == 0 and first_failure is None:
            exact_matches += 1
        elif first_failure is None:
            first_failure = n
        if n in (1, 2, 3, 4, 5, 6, 10, 20):
            rows.append({
                "n": n,
                "conjectured": conjectured,
                "actual": actual,
                "abs_error": err,
                "rel_error": err / actual,
            })
    return {
        "exact_zero_error_prefix_cases": exact_matches,
        "first_counterexample_n": first_failure,
        "sample_points": rows,
    }


def demo_finite_suite_interpolation_bypass(k: int = 10) -> dict:
    """
    Against any finite k-point exact_numeric_verifier suite S = {1 through k},
    g(x) = prod_{i=1}^k (x - i) achieves exact Fraction(0) on 100% of verifier inputs
    while failing outside S.
    """
    def g(x: Fraction) -> Fraction:
        out = Fraction(1, 1)
        for i in range(1, k + 1):
            out *= (x - i)
        return out

    suite_errors = [g(Fraction(i, 1)) for i in range(1, k + 1)]
    max_suite_err = max(abs(e) for e in suite_errors)
    outside_val = g(Fraction(k + 1, 1))
    return {
        "verifier_points_tested": k,
        "max_exact_verifier_error": str(max_suite_err),
        "outside_point": k + 1,
        "outside_exact_error": int(outside_val),
    }


def main() -> None:
    report = {
        "problem_id": "FORM-21305",
        "spec_audit": audit_spec_structure(),
        "loophole_A_rational_grid_blindness": demo_rational_grid_blindness(120),
        "loophole_B_small_n_exact_false_positive": demo_small_n_moser_circle(),
        "loophole_C_finite_suite_interpolation_bypass": demo_finite_suite_interpolation_bypass(10),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
