import fractions
import json
import math

SPEC = {
    "id": "FORM-21307",
    "title": "On the open problem OQ. 610",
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
        "verifier_repo": "verifiers/pending/form-21307",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2001, 0 citations)",
            "url": "https://openalex.org/W2049026753",
        }
    ],
}


def audit_statement_specificity(spec: dict) -> dict:
    text = f"{spec['title']} {spec['statement']}".lower()
    statement_tokens = spec["statement"].replace("\u203a", " ").split()
    title_tokens = spec["title"].split()
    all_tokens = [t.strip(".,;:()[]{}") for t in title_tokens + statement_tokens]

    quantifiers = {"forall", "exists", "every", "any", "prove", "show", "determine", "find"}
    found_quantifiers = [t for t in all_tokens if t.lower() in quantifiers]
    found_math_ops = [op for op in ["=", "<=", ">=", "<", ">"] if op in text]

    verifier_pending = spec["verification"]["verifier_repo"].startswith("verifiers/pending/")
    return {
        "title_word_count": len(title_tokens),
        "statement_word_count": len(statement_tokens),
        "found_quantifiers": found_quantifiers,
        "found_math_ops": found_math_ops,
        "verifier_pending": verifier_pending,
    }


def demonstrate_exact_numeric_false_positive() -> dict:
    def is_prime(num: int) -> bool:
        if num < 2:
            return False
        for d in range(2, math.isqrt(num) + 1):
            if num % d == 0:
                return False
        return True

    sample_n = list(range(1, 41))
    sample_passes = sum(1 for n in sample_n if is_prime(n * n - n + 41))
    counterexample_n = 41
    counterexample_val = counterexample_n * counterexample_n - counterexample_n + 41

    off_grid_x = fractions.Fraction(101, 2)
    poly_diff_at_123 = [
        (fractions.Fraction(x, 1) - 1)
        * (fractions.Fraction(x, 1) - 2)
        * (fractions.Fraction(x, 1) - 3)
        for x in (1, 2, 3)
    ]
    poly_diff_off_grid = (off_grid_x - 1) * (off_grid_x - 2) * (off_grid_x - 3)

    return {
        "euler_prime_samples_tested": len(sample_n),
        "euler_prime_samples_passed": sample_passes,
        "euler_counterexample_n": counterexample_n,
        "euler_counterexample_value": counterexample_val,
        "euler_counterexample_is_prime": is_prime(counterexample_val),
        "poly_exact_zeros_on_1_2_3": all(v == 0 for v in poly_diff_at_123),
        "poly_exact_value_at_50_5": str(poly_diff_off_grid),
    }


def main() -> None:
    spec_audit = audit_statement_specificity(SPEC)
    numeric_demo = demonstrate_exact_numeric_false_positive()

    criteria = SPEC["verification"]["criteria"]
    tier = SPEC["verification"]["tier"]
    adapter = SPEC["verification"]["adapter"]

    has_disjunctive_bypass = " or " in criteria.lower()
    tier_adapter_mismatch = (tier == "tier1_formal") and (adapter == "exact_numeric_verifier")

    assert len(spec_audit["found_quantifiers"]) == 0
    assert len(spec_audit["found_math_ops"]) == 0
    assert spec_audit["verifier_pending"] is True
    assert has_disjunctive_bypass is True
    assert tier_adapter_mismatch is True
    assert numeric_demo["euler_prime_samples_passed"] == 40
    assert numeric_demo["euler_counterexample_is_prime"] is False
    assert numeric_demo["poly_exact_zeros_on_1_2_3"] is True
    assert numeric_demo["poly_exact_value_at_50_5"] != "0"

    report = {
        "problem_id": SPEC["id"],
        "loopholes_confirmed": [
            "vacuous_catalog_statement_opaque_ref_OQ_610",
            "pending_unimplemented_verifier_repo",
            "tier1_formal_with_exact_numeric_verifier_mismatch",
            "disjunctive_criteria_bypass_formal_or_numeric",
        ],
        "spec_specificity": spec_audit,
        "tier_adapter_mismatch": {
            "tier": tier,
            "adapter": adapter,
            "has_disjunctive_bypass": has_disjunctive_bypass,
        },
        "quantitative_false_positive_demo": numeric_demo,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
