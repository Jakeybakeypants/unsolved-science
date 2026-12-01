import json
from fractions import Fraction

SPEC = {
    "id": "FORM-21807",
    "title": "Some open questions in real algebraic geometry",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (2022, 9 citations) in Mathematics > "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21807",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "agent_prompt_hint": (
        "Read source paper (https://doi.org/10.22199/issn.0717-6279-5278) "
        "for FORM-21807 (Number Theory), extract a loophole-free verifiable "
        "problem statement (exact_numeric_verifier), run attempts locally, "
        "and open a PR."
    ),
}


def poly(x: Fraction) -> Fraction:
    return Fraction(10_000_000) * (x * x - Fraction(2)) ** 2 - Fraction(1)


def main() -> None:
    stmt_lower = SPEC["statement"].lower()
    rag_terms = [
        "real algebraic",
        "semi-algebraic",
        "semialgebraic",
        "polynomial",
        "positivstellensatz",
        "betti",
        "forall",
        "exists",
        "conjecture",
        "theorem",
    ]
    found_terms = [t for t in rag_terms if t in stmt_lower]
    assert len(found_terms) == 0, "Expected zero problem-specific math terms"

    is_plural_survey = "questions" in SPEC["title"].lower()
    is_pending_verifier = "pending/" in SPEC["verification"]["verifier_repo"]
    has_or_escape = " or exact algebraic/numeric " in SPEC["verification"]["criteria"]
    subfield_mismatch = (
        "real algebraic geometry" in SPEC["title"].lower()
        and SPEC["subfield"] == "Number Theory"
    )

    # Quantitative proof: exact_numeric_verifier cannot replace tier1_formal
    # proofs over real algebraic sets. For P(x) = 10^7*(x^2 - 2)^2 - 1,
    # every rational p/q with 1 <= q <= 50 satisfies P(p/q) > 0, whereas
    # P(sqrt(2)) = -1 < 0 and P(141421/100000) < 0.
    tested = 0
    min_on_grid = None
    for q in range(1, 51):
        for p in range(-2 * q, 2 * q + 1):
            val = poly(Fraction(p, q))
            tested += 1
            if min_on_grid is None or val < min_on_grid:
                min_on_grid = val

    witness = Fraction(141421, 100000)
    witness_val = poly(witness)

    assert min_on_grid is not None and min_on_grid > 0
    assert witness_val < 0

    report = {
        "problem_id": SPEC["id"],
        "loopholes_confirmed": {
            "boilerplate_statement_zero_math_terms": len(found_terms) == 0,
            "plural_survey_missing_target": is_plural_survey,
            "pending_verifier_repo": is_pending_verifier,
            "tier1_formal_numeric_or_escape": has_or_escape,
            "subfield_misclassification": subfield_mismatch,
        },
        "numeric_verifier_blindspot": {
            "rational_points_tested_q_le_50": tested,
            "min_exact_value_on_grid": str(min_on_grid),
            "min_grid_float": float(min_on_grid),
            "false_positive_all_grid_positive": min_on_grid > 0,
            "counterexample_witness": str(witness),
            "counterexample_exact_value": str(witness_val),
            "counterexample_float": float(witness_val),
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
