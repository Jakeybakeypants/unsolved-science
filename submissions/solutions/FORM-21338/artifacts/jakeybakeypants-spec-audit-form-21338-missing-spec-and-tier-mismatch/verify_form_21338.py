import json
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21338",
    "title": "On the open problems OQ. 451 and OQ. 530",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21338",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2001, 0 citations)",
            "url": "https://openalex.org/W2410938641",
        }
    ],
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    title = spec["title"]
    verif = spec["verification"]
    mentions_oq451 = "OQ. 451" in stmt
    mentions_oq530 = "OQ. 530" in stmt
    math_tokens = [
        tok
        for tok in ["=", "<", ">", "forall", "exists", "theorem", "lemma"]
        if tok in stmt.lower()
    ]
    is_pending_verifier = verif["verifier_repo"].startswith("verifiers/pending/")
    has_or_escape = " or " in verif["criteria"].lower()
    tier_adapter_mismatch = (
        verif["tier"] == "tier1_formal"
        and verif["adapter"] == "exact_numeric_verifier"
    )
    bundled_problems = 2
    total_states = 2 ** bundled_problems
    ambiguous_mixed_states = total_states - 2
    return {
        "title_length": len(title),
        "statement_length": len(stmt),
        "mentions_oq451_in_statement": mentions_oq451,
        "mentions_oq530_in_statement": mentions_oq530,
        "math_predicate_tokens_found": len(math_tokens),
        "is_pending_verifier": is_pending_verifier,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "criteria_has_disjunctive_escape": has_or_escape,
        "compute_runs_on": verif["compute_runs_on"],
        "bundled_ambiguous_fraction": ambiguous_mixed_states / total_states,
    }


def demo_exact_numeric_vs_formal_proof() -> dict:
    # Demonstrates why exact numeric verification with zero approximation
    # (adapter: exact_numeric_verifier) is unsound as a tier1_formal proof
    # substitute for universal claims in Geometry & Topology.
    # Consider the exact rational polynomial claim: forall x in [1, 2],
    # f(x) = (x^2 - 2)^2 - 1/(2*10^8) > 0.
    eps = Fraction(1, 200_000_000)
    max_q = 100
    tested = 0
    passed = 0
    min_val = None
    for q in range(1, max_q + 1):
        for p in range(q, 2 * q + 1):
            if math.gcd(p, q) != 1:
                continue
            x = Fraction(p, q)
            val = (x * x - 2) ** 2 - eps
            tested += 1
            if val > 0:
                passed += 1
            if min_val is None or val < min_val:
                min_val = val

    # Exact rational counterexample via Pell convergent 577/408 near sqrt(2)
    cx = Fraction(577, 408)
    cval = (cx * cx - 2) ** 2 - eps

    # IEEE-754 binary64 error on the unit-square diagonal norm sqrt(2)^2 - 2 = 0
    float_err = abs(math.sqrt(2.0) ** 2 - 2.0)

    return {
        "exact_rational_points_tested": tested,
        "exact_rational_points_passed": passed,
        "bounded_pass_rate": passed / tested,
        "min_val_on_q_le_100": float(min_val),
        "counterexample_x": str(cx),
        "counterexample_f_exact": str(cval),
        "counterexample_is_negative": cval < 0,
        "float_ulp_error_on_pythagorean_identity": float_err,
    }


def main() -> None:
    completeness = audit_spec_completeness(SPEC)
    soundness = demo_exact_numeric_vs_formal_proof()
    report = {
        "problem_id": SPEC["id"],
        "completeness_audit": completeness,
        "exact_numeric_soundness_gap": soundness,
    }
    print(json.dumps(report, indent=2))
    assert not completeness["mentions_oq451_in_statement"]
    assert not completeness["mentions_oq530_in_statement"]
    assert completeness["math_predicate_tokens_found"] == 0
    assert completeness["is_pending_verifier"]
    assert completeness["tier_adapter_mismatch"]
    assert soundness["exact_rational_points_passed"] == soundness["exact_rational_points_tested"]
    assert soundness["counterexample_is_negative"]
    assert soundness["float_ulp_error_on_pythagorean_identity"] > 0.0


if __name__ == "__main__":
    main()
