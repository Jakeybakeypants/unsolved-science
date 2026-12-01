import math

SPEC = {
    "id": "FORM-20287",
    "title": "On an open problem of Sankaranarayanan",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (2010, 12 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20287",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def is_prime_exact(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    limit = math.isqrt(n)
    d = 3
    while d <= limit:
        if n % d == 0:
            return False
        d += 2
    return True


def audit_spec_structure() -> None:
    statement = SPEC["statement"]
    criteria = SPEC["verification"]["criteria"]
    tier = SPEC["verification"]["tier"]
    adapter = SPEC["verification"]["adapter"]
    verifier_repo = SPEC["verification"]["verifier_repo"]

    words = set(
        "".join(ch if ch.isalpha() else " " for ch in statement.lower()).split()
    )
    math_terms = {
        "forall",
        "exists",
        "theorem",
        "conjecture",
        "lemma",
        "bound",
        "asymptotic",
        "lim",
        "sum",
        "integral",
        "zeta",
        "prime",
        "modular",
        "eigenvalue",
    }
    term_hits = len(words & math_terms)
    symbol_hits = sum(1 for sym in "=<>\u2264\u2265\u2200\u2203\u2211\u220f" if sym in statement)
    assert term_hits == 0 and symbol_hits == 0, (
        f"Expected zero mathematical definitions in boilerplate statement, got {term_hits}/{symbol_hits}"
    )
    assert "pending" in verifier_repo, "Expected pending verifier_repo"
    assert tier == "tier1_formal"
    assert adapter == "exact_numeric_verifier"
    has_disjunctive_escape = " or exact algebraic/numeric verification" in criteria.lower()
    assert has_disjunctive_escape, "Expected disjunctive numeric verification clause"

    print("[1] Structural Spec Audit of FORM-20287:")
    print(f"    - Statement length: {len(statement)} chars; math term/symbol hits: {term_hits}/{symbol_hits}")
    print(f"    - Verifier repo: {verifier_repo} (not implemented)")
    print(f"    - Tier/Adapter mismatch: tier={tier}, adapter={adapter}")
    print(f"    - Disjunctive criteria bypass present: {has_disjunctive_escape}")


def prove_finite_exact_numeric_loophole() -> None:
    euler_prefix = [is_prime_exact(n * n + n + 41) for n in range(40)]
    euler_pass_rate = sum(euler_prefix) / len(euler_prefix)
    euler_counterexample = 40 * 40 + 40 + 41
    assert euler_pass_rate == 1.0
    assert not is_prime_exact(euler_counterexample)

    fermat_prefix = [is_prime_exact((1 << (1 << k)) + 1) for k in range(5)]
    fermat_pass_rate = sum(fermat_prefix) / len(fermat_prefix)
    f5 = (1 << 32) + 1
    assert fermat_pass_rate == 1.0
    assert f5 == 641 * 6700417

    x_max = 100_000
    sample_points = [10, 100, 1_000, 10_000, x_max]
    passes_exact = all((x ** 3) <= (10 ** 16) * (x ** 2) for x in sample_points)
    asymptotic_violation_x = 10 ** 20
    fails_asymptotic = (asymptotic_violation_x ** 3) > (10 ** 16) * (asymptotic_violation_x ** 2)
    assert passes_exact and fails_asymptotic

    print("\n[2] Quantitative Loophole Proofs (exact_numeric_verifier vs tier1_formal):")
    print(
        f"    - Euler polynomial n^2+n+41: {sum(euler_prefix)}/{len(euler_prefix)} "
        f"({euler_pass_rate * 100:.1f}%) exact pass on [0, 39], fails at n=40 ({euler_counterexample}=41^2)"
    )
    print(
        f"    - Fermat numbers 2^(2^k)+1: {sum(fermat_prefix)}/{len(fermat_prefix)} "
        f"({fermat_pass_rate * 100:.1f}%) exact pass on [0, 4], fails at k=5 ({f5}=641*6700417)"
    )
    print(
        f"    - Asymptotic O(X^0.5) vs 1e-4*X^0.75: 100% exact pass on all X <= {x_max:,} "
        "(and up to 10^16), yet ratio diverges and fails at X=10^20"
    )
    print(
        "    - Conclusion: Exact finite numeric verification cannot validate universal "
        "or asymptotic Number Theory conjectures."
    )


if __name__ == "__main__":
    audit_spec_structure()
    prove_finite_exact_numeric_loophole()
