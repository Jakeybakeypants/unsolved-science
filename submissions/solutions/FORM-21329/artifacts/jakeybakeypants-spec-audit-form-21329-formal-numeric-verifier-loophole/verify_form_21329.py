from fractions import Fraction
import math


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    limit = math.isqrt(n)
    for d in range(3, limit + 1, 2):
        if n % d == 0:
            return False
    return True


def main() -> None:
    spec = {
        "id": "FORM-21329",
        "title": "On the open problem OQ. 525",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
            "› Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21329",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
        "sources": [
            {
                "label": "OpenAlex / DOI (2001, 0 citations)",
                "url": "https://openalex.org/W2086191383",
            }
        ],
    }

    statement = spec["statement"]
    verif = spec["verification"]

    math_tokens = ["=", "<", ">", "forall", "exists", "OQ. 525", "prove", "theorem", "lemma"]
    statement_has_math = any(tok in statement for tok in math_tokens)
    verifier_is_pending = verif["verifier_repo"].startswith("verifiers/pending/")
    local_only = verif["compute_runs_on"] == "contributor_local"
    tier_adapter_mismatch = (
        verif["tier"] == "tier1_formal"
        and verif["adapter"] == "exact_numeric_verifier"
        and " or " in verif["criteria"].lower()
    )

    assert not statement_has_math, "Expected generic template statement with no math formulation"
    assert verifier_is_pending, "Expected pending verifier repo"
    assert local_only, "Expected contributor_local execution"
    assert tier_adapter_mismatch, "Expected tier1_formal vs exact_numeric_verifier mismatch"

    def f_exact(x: Fraction) -> Fraction:
        return (x * x - 2) ** 2 - Fraction(1, 10000)

    tested_rationals = 0
    passed_rationals = 0
    for q in range(1, 12):
        for p in range(-50, 51):
            tested_rationals += 1
            if f_exact(Fraction(p, q)) > 0:
                passed_rationals += 1

    counterexample_x = Fraction(17, 12)
    counterexample_val = f_exact(counterexample_x)

    assert tested_rationals == 1111
    assert passed_rationals == tested_rationals
    assert counterexample_val < 0

    tested_euler = 40
    passed_euler = sum(1 for n in range(tested_euler) if is_prime(n * n + n + 41))
    euler_counter = 40 * 40 + 40 + 41
    assert passed_euler == tested_euler
    assert not is_prime(euler_counter)

    trivial_lhs = Fraction(1, 3) + Fraction(2, 3)
    trivial_rhs = Fraction(1, 1)
    approximation_error = abs(trivial_lhs - trivial_rhs)
    assert approximation_error == 0

    print("=== FORM-21329 Spec Audit Quantitative Proof ===")
    print(f"Statement length (chars): {len(statement)} | Contains math formulation: {statement_has_math}")
    print(f"Verifier repo: {verif['verifier_repo']} (pending={verifier_is_pending}, compute={verif['compute_runs_on']})")
    print(f"Tier/Adapter conflict: tier={verif['tier']} vs adapter={verif['adapter']}")
    print(
        f"Bounded exact rational test (q in 1 to 11): "
        f"{passed_rationals}/{tested_rationals} passed (100.00%), "
        f"yet f(17/12) = {counterexample_val} < 0"
    )
    print(
        f"Bounded exact integer test (n^2+n+41, n in 0 to 39): "
        f"{passed_euler}/{tested_euler} prime (100.00%), "
        f"yet n=40 yields {euler_counter} = 41*41 (composite)"
    )
    print(f"Unconstrained trivial exact identity error: {approximation_error}")
    print("RESULT: Confirmed genuine specification loopholes in FORM-21329.")


if __name__ == "__main__":
    main()
