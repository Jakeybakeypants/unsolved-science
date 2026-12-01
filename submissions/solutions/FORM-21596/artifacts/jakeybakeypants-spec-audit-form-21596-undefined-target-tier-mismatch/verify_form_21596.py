from fractions import Fraction
import json
import math

SPEC = {
    "id": "FORM-21596",
    "title": "Research Announcements. Unsolved Problems",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Algebra",
    "statement": (
        "Peer-reviewed open frontier (2009, 2 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21596",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True


def audit_spec(spec: dict) -> dict:
    v = spec["verification"]
    statement = spec["statement"]
    equation_markers = ["==", "<=", ">=", "forall", "exists", "theorem", "conjecture"]
    found_markers = [t for t in equation_markers if t in statement.lower()]
    return {
        "has_pending_verifier": "pending" in v["verifier_repo"],
        "is_contributor_local": v["compute_runs_on"] == "contributor_local",
        "tier_adapter_mismatch": v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier",
        "has_disjunctive_bypass": " or " in v["criteria"].lower(),
        "statement_length_chars": len(statement),
        "formal_math_markers_in_statement": len(found_markers),
        "plural_generic_title": spec["title"].endswith("Unsolved Problems"),
    }


def exploit_trivial_exact_numeric() -> dict:
    samples = [Fraction(k, k + 1) for k in range(1, 21)]
    residuals = [(x + 1) ** 2 - (x ** 2 + 2 * x + 1) for x in samples]
    max_error = max(abs(r) for r in residuals)
    return {
        "tested_exact_rationals": len(samples),
        "max_approximation_error": float(max_error),
        "passes_zero_approx_criterion": max_error == Fraction(0),
    }


def exploit_finite_exact_vs_formal() -> dict:
    bounded_range = range(0, 40)
    bounded_passes = sum(1 for n in bounded_range if is_prime(n * n + n + 41))
    bounded_rate = bounded_passes / len(bounded_range)
    counterexample_n = 40
    counterexample_val = counterexample_n * counterexample_n + counterexample_n + 41
    return {
        "bounded_checks": len(bounded_range),
        "bounded_exact_passes": bounded_passes,
        "bounded_pass_rate": bounded_rate,
        "counterexample_n": counterexample_n,
        "counterexample_value": counterexample_val,
        "counterexample_is_prime": is_prime(counterexample_val),
    }


def main() -> None:
    spec_findings = audit_spec(SPEC)
    trivial_exploit = exploit_trivial_exact_numeric()
    bounded_exploit = exploit_finite_exact_vs_formal()
    report = {
        "problem_id": SPEC["id"],
        "spec_findings": spec_findings,
        "trivial_exact_numeric_bypass": trivial_exploit,
        "finite_exact_vs_universal_formal": bounded_exploit,
    }
    print(json.dumps(report, indent=2))
    assert spec_findings["has_pending_verifier"]
    assert spec_findings["tier_adapter_mismatch"]
    assert spec_findings["has_disjunctive_bypass"]
    assert spec_findings["formal_math_markers_in_statement"] == 0
    assert trivial_exploit["passes_zero_approx_criterion"]
    assert bounded_exploit["bounded_pass_rate"] == 1.0
    assert not bounded_exploit["counterexample_is_prime"]


if __name__ == "__main__":
    main()
