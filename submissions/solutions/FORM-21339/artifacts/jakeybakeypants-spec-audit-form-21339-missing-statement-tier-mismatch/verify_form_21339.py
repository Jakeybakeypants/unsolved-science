import fractions
import math


SPEC = {
    "id": "FORM-21339",
    "title": "On the open problem OQ. 545",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
        "> Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21339",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_structure(spec):
    statement = spec["statement"]
    verif = spec["verification"]

    predicate_markers = ["=", "<=", ">=", "forall", "exists", "theorem", "conjecture", "prove", "let "]
    lower_stmt = statement.lower()
    marker_hits = sum(1 for tok in predicate_markers if tok in lower_stmt)

    has_pending_verifier = verif["verifier_repo"].startswith("verifiers/pending/")
    tier_adapter_mismatch = (
        verif["tier"] == "tier1_formal"
        and verif["adapter"] == "exact_numeric_verifier"
    )
    has_disjunction = " or " in verif["criteria"].lower()
    runs_locally = verif["compute_runs_on"] == "contributor_local"

    assert marker_hits == 0, f"Unexpected math markers: {marker_hits}"
    assert has_pending_verifier, "Expected pending verifier repo"
    assert tier_adapter_mismatch, "Expected tier1_formal vs exact_numeric_verifier mismatch"
    assert has_disjunction, "Expected disjunctive acceptance criteria"
    assert runs_locally, "Expected contributor_local execution"

    return {
        "statement_chars": len(statement),
        "statement_words": len(statement.split()),
        "math_predicate_markers": marker_hits,
        "has_pending_verifier": has_pending_verifier,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "has_disjunction": has_disjunction,
        "runs_locally": runs_locally,
    }


def demonstrate_disjunctive_numeric_exploit():
    lhs = fractions.Fraction(1, 2) + fractions.Fraction(1, 3)
    rhs = fractions.Fraction(5, 6)
    exact_error = abs(lhs - rhs)
    assert exact_error == 0

    def is_prime(k):
        if k < 2:
            return False
        for d in range(2, math.isqrt(k) + 1):
            if k % d == 0:
                return False
        return True

    finite_sample = 40
    passes = sum(1 for n in range(finite_sample) if is_prime(n * n + n + 41))
    finite_pass_rate = passes / finite_sample
    counterexample_val = 40 * 40 + 40 + 41
    counterexample_is_prime = is_prime(counterexample_val)

    assert finite_pass_rate == 1.0
    assert not counterexample_is_prime and counterexample_val == 1681

    return {
        "trivial_exact_error": float(exact_error),
        "finite_exact_cases": finite_sample,
        "finite_exact_pass_rate": finite_pass_rate,
        "counterexample_n": 40,
        "counterexample_value": counterexample_val,
        "counterexample_is_prime": counterexample_is_prime,
    }


def main():
    struct_report = audit_spec_structure(SPEC)
    exploit_report = demonstrate_disjunctive_numeric_exploit()

    print("=== FORM-21339 Spec Audit Verification ===")
    for k, v in struct_report.items():
        print(f"spec.{k}: {v}")
    for k, v in exploit_report.items():
        print(f"exploit.{k}: {v}")
    print("RESULT: Confirmed genuine specification loopholes in FORM-21339.")


if __name__ == "__main__":
    main()
