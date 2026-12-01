import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21315",
    "title": "On the open problem OQ. 567",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "source_type": "openalex_literature",
    "publication_year": 2001,
    "cited_by_count": 0,
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21315",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def audit_statement_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    expected_boilerplate = (
        f"Peer-reviewed open frontier ({spec['publication_year']}, "
        f"{spec['cited_by_count']} citations) in {spec['field']} \u203a "
        f"{spec['subfield']}. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    )
    math_operators = [
        "=", "<", ">", "<=", ">=", "\u2200", "\u2203", "\u2211", "\u222b", "\u2264", "\u2265"
    ]
    found_ops = [op for op in math_operators if op in stmt]
    return {
        "is_pure_boilerplate": stmt == expected_boilerplate,
        "statement_length": len(stmt),
        "found_math_operators": found_ops,
        "has_pending_verifier": spec["verification"]["verifier_repo"].startswith("verifiers/pending/"),
    }


def simulate_tier1_exact_numeric_loophole() -> dict:
    # Demonstrate why pairing tier1_formal with exact_numeric_verifier and
    # "Formal proof OR exact algebraic/numeric verification" admits false positives:
    # False universal claim: for all integers n >= 1, sum_{k=1..n} 1/k^2 <= 41/25 (1.64).
    # Because pi^2 / 6 = 1.644934..., this claim holds with zero approximation on
    # every exact rational partial sum for 1 <= n <= 200, yet fails by n <= 250.
    threshold = Fraction(41, 25)
    partial_sum = Fraction(0, 1)
    bounded_passes = 0
    first_counterexample = None
    counterexample_excess = 0.0

    for n in range(1, 251):
        partial_sum += Fraction(1, n * n)
        if n <= 200 and partial_sum <= threshold:
            bounded_passes += 1
        if first_counterexample is None and partial_sum > threshold:
            first_counterexample = n
            counterexample_excess = float(partial_sum - threshold)

    return {
        "bounded_test_count": 200,
        "bounded_exact_passes": bounded_passes,
        "bounded_pass_rate": bounded_passes / 200.0,
        "first_counterexample_n": first_counterexample,
        "counterexample_excess": counterexample_excess,
    }


def main() -> None:
    stmt_audit = audit_statement_completeness(SPEC)
    loophole_demo = simulate_tier1_exact_numeric_loophole()

    assert stmt_audit["is_pure_boilerplate"] is True
    assert len(stmt_audit["found_math_operators"]) == 0
    assert stmt_audit["has_pending_verifier"] is True
    assert SPEC["verification"]["tier"] == "tier1_formal"
    assert SPEC["verification"]["adapter"] == "exact_numeric_verifier"
    assert loophole_demo["bounded_exact_passes"] == 200
    assert loophole_demo["first_counterexample_n"] is not None
    assert loophole_demo["first_counterexample_n"] > 200

    report = {
        "problem_id": SPEC["id"],
        "statement_audit": stmt_audit,
        "verification_mismatch": {
            "tier": SPEC["verification"]["tier"],
            "adapter": SPEC["verification"]["adapter"],
            "disjunction_allows_numeric_substitute": " or exact algebraic/numeric " in SPEC["verification"]["criteria"],
        },
        "quantifier_loophole_demo": loophole_demo,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
