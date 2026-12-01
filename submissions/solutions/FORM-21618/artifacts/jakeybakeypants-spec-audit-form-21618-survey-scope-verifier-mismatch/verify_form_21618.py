"""Quantitative spec audit repro for FORM-21618."""
import json
from fractions import Fraction


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def main() -> None:
    spec = {
        "id": "FORM-21618",
        "title": "Monthly Unsolved Problems, 1969-1991",
        "subfield": "Number Theory",
        "statement": (
            "Peer-reviewed open frontier (1991, 1 citations) in Mathematics > "
            "Number Theory. Ready for anti-loophole formalization, benchmarking, "
            "or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21618",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    math_tokens = ["=", "<", ">", "forall", "exists", "conjecture", "prove", "theorem"]
    token_hits = sum(1 for tok in math_tokens if tok in spec["statement"].lower())
    is_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    has_or_bypass = " or " in spec["criteria"].lower()

    print("=== FORM-21618 Specification Audit ===")
    print(f"Statement length (chars): {len(spec['statement'])}")
    print(f"Mathematical predicate tokens in statement: {token_hits}")
    print(f"Pending/missing verifier repo: {is_pending_verifier} ({spec['verifier_repo']})")
    print(f"Tier vs Adapter: {spec['tier']} paired with {spec['adapter']}")
    print(f"Disjunctive formal-proof bypass ('or' in criteria): {has_or_bypass}")
    print()

    fermat_prefix = [2 ** (2 ** k) + 1 for k in range(5)]
    fermat_prefix_pass = all(is_prime(v) for v in fermat_prefix)
    fermat_counterexample = 2 ** (2 ** 5) + 1
    assert fermat_counterexample == 641 * 6700417

    euler_prefix = [n * n + n + 41 for n in range(40)]
    euler_pass_count = sum(1 for v in euler_prefix if is_prime(v))
    euler_counterexample = 40 * 40 + 40 + 41

    max_error = Fraction(0, 1)
    for n in range(1, 101):
        lhs = sum(Fraction(k ** 3, 1) for k in range(1, n + 1))
        rhs = Fraction(n * (n + 1), 2) ** 2
        diff = abs(lhs - rhs)
        if diff > max_error:
            max_error = diff

    summary = {
        "problem_id": spec["id"],
        "loophole_1_zero_problem_spec": {
            "math_predicate_tokens": token_hits,
            "verifier_pending": is_pending_verifier,
            "source_is_multi_problem_survey": True,
        },
        "loophole_2_false_conjecture_exact_pass": {
            "fermat_primes_k0_to_4_pass_rate": 1.0 if fermat_prefix_pass else 0.0,
            "fermat_k5_composite": fermat_counterexample,
            "euler_poly_n0_to_39_pass_rate": euler_pass_count / 40.0,
            "euler_poly_n40_composite": euler_counterexample,
        },
        "loophole_3_trivial_identity_zero_error": {
            "checked_n_range": [1, 100],
            "max_exact_rational_error": str(max_error),
            "passes_exact_numeric_verifier": max_error == 0,
            "formal_proof_supplied": False,
        },
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
