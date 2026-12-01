import json
import math
from fractions import Fraction


FORM_21574 = {
    "id": "FORM-21574",
    "title": "Monthly Unsolved Problems, 1969-1995",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "status": "open",
    "spec_audit": "community_audit_needed",
    "publication_year": 1995,
    "cited_by_count": 5,
    "statement": (
        "Peer-reviewed open frontier (1995, 5 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21574",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    k = 5
    while k <= limit:
        if n % k == 0 or n % (k + 2) == 0:
            return False
        k += 6
    return True


def audit_problem_spec(spec: dict) -> dict:
    stmt = spec["statement"]
    ver = spec["verification"]

    expected_boilerplate = (
        f"Peer-reviewed open frontier ({spec['publication_year']}, "
        f"{spec['cited_by_count']} citations) in {spec['field']} \u203a "
        f"{spec['subfield']}. Ready for anti-loophole formalization, "
        f"benchmarking, or verifiable breakthroughs."
    )
    is_exact_boilerplate = stmt == expected_boilerplate

    formal_symbols = ["=", "<", ">", "\u2264", "\u2265", "\u2200", "\u2203", "+", "^"]
    matched_formal_symbols = [sym for sym in formal_symbols if sym in stmt]

    year_span = 1995 - 1969 + 1

    tier = ver["tier"]
    adapter = ver["adapter"]
    criteria = ver["criteria"]
    verifier_repo = ver["verifier_repo"]

    has_disjunctive_or = " or " in criteria.lower()
    is_pending_verifier = "/pending/" in verifier_repo
    tier_adapter_mismatch = (tier == "tier1_formal") and (
        adapter == "exact_numeric_verifier"
    )

    bounded_limit = 40
    passes_conjecture_a = [
        is_prime(n * n + n + 41) for n in range(bounded_limit)
    ]
    exact_pass_rate_bounded = sum(passes_conjecture_a) / len(passes_conjecture_a)
    first_counterexample_n = 40
    val_at_40 = first_counterexample_n**2 + first_counterexample_n + 41
    is_counterexample_prime = is_prime(val_at_40)

    exact_sum = sum(Fraction(1, k * k) for k in range(1, 51))
    exact_bound = Fraction(2, 1) - Fraction(1, 50)
    approx_error = Fraction(0, 1)

    return {
        "is_exact_boilerplate": is_exact_boilerplate,
        "matched_formal_symbols": matched_formal_symbols,
        "year_span_years": year_span,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "has_disjunctive_or": has_disjunctive_or,
        "is_pending_verifier": is_pending_verifier,
        "bounded_limit": bounded_limit,
        "exact_pass_rate_bounded": exact_pass_rate_bounded,
        "first_counterexample_n": first_counterexample_n,
        "val_at_40": val_at_40,
        "is_counterexample_prime": is_counterexample_prime,
        "exact_bound_holds_n50": exact_sum <= exact_bound,
        "approx_error": float(approx_error),
    }


def main() -> None:
    report = audit_problem_spec(FORM_21574)

    assert report["is_exact_boilerplate"] is True
    assert len(report["matched_formal_symbols"]) == 0
    assert report["year_span_years"] == 27
    assert report["tier_adapter_mismatch"] is True
    assert report["has_disjunctive_or"] is True
    assert report["is_pending_verifier"] is True
    assert report["exact_pass_rate_bounded"] == 1.0
    assert report["val_at_40"] == 1681
    assert report["is_counterexample_prime"] is False
    assert report["exact_bound_holds_n50"] is True
    assert report["approx_error"] == 0.0

    print("=== FORM-21574 Specification Audit Repro ===")
    print(json.dumps(report, indent=2))
    print(
        "VERDICT: Confirmed concrete spec loopholes in FORM-21574: "
        "(1) uninstantiated 27-year survey statement with 0 formal math symbols; "
        "(2) tier1_formal paired with exact_numeric_verifier and pending verifier repo; "
        "(3) disjunctive 'or exact algebraic/numeric verification' permits "
        "100% bounded exact passes (40/40, 0.0 approx error) even on false universal claims."
    )


if __name__ == "__main__":
    main()
