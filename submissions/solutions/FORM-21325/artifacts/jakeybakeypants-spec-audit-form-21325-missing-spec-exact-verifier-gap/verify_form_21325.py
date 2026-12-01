import json
from fractions import Fraction
import time

SPEC = {
    "id": "FORM-21325",
    "title": "On the open problem OQ. 511",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "spec_audit": "community_audit_needed",
    "source_type": "openalex_literature",
    "publication_year": 2001,
    "cited_by_count": 0,
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
        "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21325",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2001, 0 citations)",
            "url": "https://openalex.org/W2046448210",
        }
    ],
}


def audit_spec_structure(spec):
    statement = spec["statement"]
    math_ops = ["=", "<", ">", "<=", ">=", "\\frac", "\\sum", "\\forall", "\u2200", "\u2203"]
    op_hits = {op: statement.count(op) for op in math_ops if statement.count(op) > 0}

    ver = spec["verification"]
    criteria_lower = ver["criteria"].lower()
    allows_exact_numeric_instead_of_proof = (
        "or exact algebraic/numeric verification" in criteria_lower
    )
    verifier_pending = ver["verifier_repo"].startswith("verifiers/pending/")
    local_only = ver["compute_runs_on"] == "contributor_local"

    return {
        "problem_id": spec["id"],
        "statement_chars": len(statement),
        "math_operator_hits": len(op_hits),
        "tier": ver["tier"],
        "adapter": ver["adapter"],
        "verifier_pending": verifier_pending,
        "local_only_compute": local_only,
        "allows_exact_numeric_instead_of_proof": allows_exact_numeric_instead_of_proof,
    }


def poly_inequality(x):
    # Universal claim to test: P(x) = (53*x - 101)^2 - 1/5000 > 0 for all x in [0, 4]
    val = 53 * x - 101
    return val * val - Fraction(1, 5000)


def demonstrate_exact_numeric_bypass():
    # Generate every reduced rational p/q in [0, 4] with 1 <= q <= 50
    grid = sorted({Fraction(p, q) for q in range(1, 51) for p in range(0, 4 * q + 1)})
    values = [poly_inequality(x) for x in grid]
    passed = sum(1 for v in values if v > 0)
    min_on_grid = min(values)

    # Counterexample at denominator q = 53 (just outside grid bound q <= 50)
    x_counter = Fraction(101, 53)
    val_counter = poly_inequality(x_counter)

    return {
        "tested_rationals_count": len(grid),
        "max_denominator_tested": 50,
        "exact_passes": passed,
        "exact_pass_rate_pct": round(100.0 * passed / len(grid), 4),
        "min_value_on_grid": str(min_on_grid),
        "counterexample_x": str(x_counter),
        "counterexample_value": str(val_counter),
        "counterexample_violates_claim": val_counter <= 0,
    }


def main():
    t0 = time.perf_counter()
    spec_report = audit_spec_structure(SPEC)
    bypass_report = demonstrate_exact_numeric_bypass()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert spec_report["math_operator_hits"] == 0
    assert spec_report["verifier_pending"] is True
    assert spec_report["local_only_compute"] is True
    assert spec_report["allows_exact_numeric_instead_of_proof"] is True
    assert bypass_report["exact_passes"] == bypass_report["tested_rationals_count"]
    assert bypass_report["counterexample_violates_claim"] is True

    output = {
        "spec_audit": spec_report,
        "exact_verifier_bypass": bypass_report,
        "elapsed_ms": round(elapsed_ms, 2),
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
