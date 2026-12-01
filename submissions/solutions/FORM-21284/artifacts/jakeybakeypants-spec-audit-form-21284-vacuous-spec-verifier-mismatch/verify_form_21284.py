import math
from fractions import Fraction


SPEC = {
    "id": "FORM-21284",
    "title": "On the open problem O.Q.650",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
        "> Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21284",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
    "compute_runs_on": "contributor_local",
    "agent_prompt_hint": (
        "Read source paper (https://openalex.org/W2255999346) for FORM-21284 "
        "(Geometry & Topology), extract a loophole-free verifiable problem "
        "statement (exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


def audit_spec_completeness(spec: dict[str, str]) -> dict[str, object]:
    statement = spec["statement"]
    math_tokens = [
        "forall",
        "exists",
        "=",
        "<",
        ">",
        "<=",
        ">=",
        "theorem",
        "conjecture",
        "manifold",
        "triangle",
        "polygon",
        "metric",
        "topology",
    ]
    cleaned = statement.replace("Mathematics > Geometry & Topology", "")
    found_tokens = [tok for tok in math_tokens if tok in cleaned.lower()]
    has_disjunctive_bypass = " or " in spec["criteria"].lower()
    verifier_pending = "pending" in spec["verifier_repo"].lower()
    local_only = spec["compute_runs_on"] == "contributor_local"
    return {
        "statement_chars": len(statement),
        "math_predicate_tokens": len(found_tokens),
        "has_disjunctive_bypass": has_disjunctive_bypass,
        "verifier_pending": verifier_pending,
        "local_only_compute": local_only,
    }


def demonstrate_exact_numeric_loophole(max_denom: int = 100) -> dict[str, object]:
    """
    Demonstrate that exact algebraic/numeric verification with zero approximation
    cannot verify universal statements in Geometry & Topology over R.

    Claim: For all real x in [0, 2], ((x^2 - 2)^2 - 1 / (2 * Q^4)) > 0.
    For every exact rational x = p / q with 1 <= q <= Q, |p^2 - 2*q^2| >= 1,
    so ((p/q)^2 - 2)^2 >= 1 / Q^4, making the inequality strictly true under
    exact Fraction arithmetic with zero approximation, yet false at x = sqrt(2).
    """
    threshold = Fraction(1, 2 * (max_denom ** 4))
    tested = 0
    passed = 0
    min_exact_val = None

    for q in range(1, max_denom + 1):
        for p in range(0, 2 * q + 1):
            if math.gcd(p, q) != 1:
                continue
            x = Fraction(p, q)
            val = (x * x - 2) ** 2 - threshold
            tested += 1
            if val > 0:
                passed += 1
            if min_exact_val is None or val < min_exact_val:
                min_exact_val = val

    x_real = math.sqrt(2.0)
    real_val = (x_real * x_real - 2.0) ** 2 - float(threshold)
    exact_counterexample_val = -threshold

    return {
        "max_denom": max_denom,
        "exact_rational_cases_tested": tested,
        "exact_rational_cases_passed": passed,
        "exact_pass_rate": passed / tested if tested else 0.0,
        "min_exact_rational_value": str(min_exact_val),
        "counterexample_x": "sqrt(2)",
        "counterexample_exact_value": str(exact_counterexample_val),
        "counterexample_float_value": real_val,
    }


def main() -> None:
    audit = audit_spec_completeness(SPEC)
    loophole = demonstrate_exact_numeric_loophole(max_denom=100)

    print("=== FORM-21284 Spec Audit Proof ===")
    print(f"Problem ID: {SPEC['id']} | Title: {SPEC['title']}")
    print(f"Tier: {SPEC['tier']} | Adapter: {SPEC['adapter']}")
    print(f"Verifier Repo: {SPEC['verifier_repo']} (pending={audit['verifier_pending']})")
    print(f"Compute Runs On: {SPEC['compute_runs_on']} (local_only={audit['local_only_compute']})")
    print(
        f"Statement Length: {audit['statement_chars']} chars | "
        f"Math Predicate Tokens: {audit['math_predicate_tokens']}"
    )
    print(f"Disjunctive Proof Bypass (' or ' in criteria): {audit['has_disjunctive_bypass']}")
    print()
    print("=== Exact Numeric Verifier vs. Tier1 Formal Proof Mismatch ===")
    print(
        f"Exact rational tests (q <= {loophole['max_denom']} in [0, 2]): "
        f"{loophole['exact_rational_cases_passed']}/{loophole['exact_rational_cases_tested']} "
        f"passed ({loophole['exact_pass_rate'] * 100:.2f}%, zero approximation)"
    )
    print(f"Minimum exact rational value: {loophole['min_exact_rational_value']} > 0")
    print(
        f"True value at x = {loophole['counterexample_x']}: "
        f"{loophole['counterexample_exact_value']} ({loophole['counterexample_float_value']:.2e}) < 0"
    )
    print(
        "Conclusion: Exact numeric verification achieves 100.00% zero-approximation "
        "pass rate on a mathematically false real geometric inequality, while the "
        "vacuous statement and pending local verifier fail to bind any concrete problem."
    )


if __name__ == "__main__":
    main()
