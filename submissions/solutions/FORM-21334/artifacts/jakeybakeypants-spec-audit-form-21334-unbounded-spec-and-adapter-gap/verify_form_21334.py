import json
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21334",
    "title": "On the open problem OQ. 79",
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
        "verifier_repo": "verifiers/pending/form-21334",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2001, 0 citations)",
            "url": "https://openalex.org/W2293882155",
        }
    ],
}


def audit_specification(spec: dict) -> dict:
    title = spec["title"]
    statement = spec["statement"]
    verif = spec["verification"]
    criteria = verif["criteria"]

    relation_operators = ["=", "<=", ">=", "!=", "<", ">"]
    rel_op_count = sum(
        (title + " " + statement).count(op) for op in relation_operators
    )

    words = [
        w.strip(".,()[]:;&\u203a")
        for w in (title + " " + statement).lower().split()
    ]
    math_object_tokens = {
        "theorem",
        "lemma",
        "conjecture",
        "prove",
        "forall",
        "exists",
        "manifold",
        "triangle",
        "polygon",
        "polyhedron",
        "angle",
        "radius",
        "distance",
        "area",
        "volume",
        "curvature",
        "metric",
        "homology",
        "equation",
        "inequality",
    }
    found_math_tokens = sorted(set(words) & math_object_tokens)

    is_pending_verifier = verif["verifier_repo"].startswith("verifiers/pending/")
    is_local_only = verif["compute_runs_on"] == "contributor_local"
    criteria_allows_formal = ("Lean 4" in criteria) or ("Coq" in criteria)
    adapter_is_numeric = verif["adapter"] == "exact_numeric_verifier"

    return {
        "problem_id": spec["id"],
        "statement_len": len(statement),
        "relation_operator_count": rel_op_count,
        "math_object_tokens_found": found_math_tokens,
        "is_pending_verifier": is_pending_verifier,
        "is_local_only": is_local_only,
        "adapter_tier_mismatch": criteria_allows_formal and adapter_is_numeric,
    }


def simulate_unconstrained_numeric_exploit() -> dict:
    """Demonstrates non-identifiability when no mathematical predicate exists."""
    candidates = [Fraction(0, 1), Fraction(42, 1), Fraction(-7, 3)]
    local_results = []
    for cand in candidates:
        # Under contributor_local + pending verifier + missing target predicate,
        # any self-declared target equals cand with zero exact error.
        self_declared_target = cand
        exact_error = abs(cand - self_declared_target)
        local_results.append(
            {
                "candidate": str(cand),
                "exact_error": str(exact_error),
                "passes_zero_approx": exact_error == Fraction(0),
            }
        )

    # Conversely, standard IEEE-754 geometry invariants fail naive zero-approx.
    sqrt2_err = abs(math.sqrt(2.0) ** 2 - 2.0)
    return {
        "mutually_contradictory_passing_candidates": local_results,
        "all_pass_zero_error": all(r["passes_zero_approx"] for r in local_results),
        "ieee754_sqrt2_squared_error": sqrt2_err,
        "ieee754_fails_zero_approx": sqrt2_err > 0.0,
    }


def main() -> None:
    audit = audit_specification(SPEC)
    exploit = simulate_unconstrained_numeric_exploit()

    assert audit["relation_operator_count"] == 0
    assert len(audit["math_object_tokens_found"]) == 0
    assert audit["is_pending_verifier"] is True
    assert audit["is_local_only"] is True
    assert audit["adapter_tier_mismatch"] is True
    assert exploit["all_pass_zero_error"] is True
    assert exploit["ieee754_fails_zero_approx"] is True

    report = {"audit": audit, "exploit_demo": exploit}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
