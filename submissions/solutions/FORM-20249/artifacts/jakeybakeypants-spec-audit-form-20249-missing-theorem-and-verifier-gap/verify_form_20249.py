from fractions import Fraction
import json

SPEC = {
    "id": "FORM-20249",
    "title": "Note on an open problem of Feng Qi.",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Analysis & PDEs",
    "publication_year": 2006,
    "cited_by_count": 15,
    "statement": (
        "Peer-reviewed open frontier (2006, 15 citations) in Mathematics \u203a "
        "Analysis & PDEs. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20249",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "<=", ">=", "forall", "exists", "integral", "lim", "sum"]
    found_tokens = [tok for tok in math_tokens if tok in stmt.lower()]
    ver = spec["verification"]
    return {
        "statement_chars": len(stmt),
        "math_relation_tokens_found": len(found_tokens),
        "verifier_is_pending": "/pending/" in ver["verifier_repo"],
        "local_self_grading": ver["compute_runs_on"] == "contributor_local",
        "allows_numeric_fallback_for_formal_tier": (
            ver["tier"] == "tier1_formal"
            and ver["adapter"] == "exact_numeric_verifier"
            and " or exact algebraic/numeric verification" in ver["criteria"]
        ),
    }


def poly_grid_blindness_demo() -> dict:
    # False universal claim: (1000*x - 314)^2 - 1/100 >= 0 for all real x >= 0.
    # Fails on (0.3139, 0.3141) with exact counterexample x = 157/500 = 0.314.
    threshold = Fraction(1, 100)
    dyadic_denom = 1024
    n_samples = 10001
    dyadic_violations = 0
    min_dyadic_val = None
    for k in range(n_samples):
        x = Fraction(k, dyadic_denom)
        val = (1000 * x - 314) ** 2 - threshold
        if val < 0:
            dyadic_violations += 1
        if min_dyadic_val is None or val < min_dyadic_val:
            min_dyadic_val = val

    x_counter = Fraction(157, 500)
    counter_val = (1000 * x_counter - 314) ** 2 - threshold
    return {
        "dyadic_samples_checked": n_samples,
        "dyadic_violations": dyadic_violations,
        "min_dyadic_margin": float(min_dyadic_val),
        "exact_counterexample_x": str(x_counter),
        "exact_counterexample_value": str(counter_val),
    }


def asymptotic_escape_demo() -> dict:
    # False universal claim: 1 + n - (1 / 10^9) * n^2 > 0 for all integers n >= 1.
    coeff = Fraction(1, 10**9)
    n_limit = 50000
    violations = 0
    min_margin = None
    for n in range(1, n_limit + 1):
        val = 1 + n - coeff * (n * n)
        if val <= 0:
            violations += 1
        if min_margin is None or val < min_margin:
            min_margin = val

    n_escape = 2 * 10**9
    escape_val = 1 + n_escape - coeff * (n_escape * n_escape)
    return {
        "integers_checked": n_limit,
        "violations_in_prefix": violations,
        "min_margin_in_prefix": float(min_margin),
        "escape_n": n_escape,
        "escape_value": float(escape_val),
    }


def main() -> None:
    completeness = audit_spec_completeness(SPEC)
    grid_demo = poly_grid_blindness_demo()
    escape_demo = asymptotic_escape_demo()

    report = {
        "problem_id": SPEC["id"],
        "spec_completeness_audit": completeness,
        "exact_numeric_false_positive_grid_demo": grid_demo,
        "exact_numeric_false_positive_asymptotic_demo": escape_demo,
    }
    print(json.dumps(report, indent=2))

    assert completeness["math_relation_tokens_found"] == 0
    assert completeness["verifier_is_pending"] is True
    assert completeness["allows_numeric_fallback_for_formal_tier"] is True
    assert grid_demo["dyadic_violations"] == 0
    assert Fraction(grid_demo["exact_counterexample_value"]) < 0
    assert escape_demo["violations_in_prefix"] == 0
    assert escape_demo["escape_value"] < 0
    print(
        "\nVERIFIED: FORM-20249 spec lacks a formal target, has a pending verifier, "
        "and admits false positives under exact_numeric_verifier."
    )


if __name__ == "__main__":
    main()
