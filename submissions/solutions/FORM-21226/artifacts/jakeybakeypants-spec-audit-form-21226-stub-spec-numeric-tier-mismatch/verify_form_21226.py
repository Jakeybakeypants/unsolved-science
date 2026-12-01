import math

SPEC = {
    "id": "FORM-21226",
    "title": "On an Open Problem from G.M.-B. 10/2008",
    "statement": (
        "Peer-reviewed open frontier (2010, 0 citations) in Mathematics "
        "› Number Theory. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21226",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def is_prime_exact(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    d = 5
    while d <= limit:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def is_square_exact(n: int) -> bool:
    r = math.isqrt(n)
    return r * r == n


def audit_spec() -> None:
    stmt = SPEC["statement"]
    ver = SPEC["verification"]
    math_tokens = ["=", "<", ">", "forall", "exists", "prove", "conjecture", "modulo"]
    token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    is_pending_verifier = "pending" in ver["verifier_repo"]
    is_local_compute = ver["compute_runs_on"] == "contributor_local"
    has_disjunctive_or = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
        and " or exact algebraic/numeric verification" in ver["criteria"]
    )
    print("=== FORM-21226 SPEC AUDIT ===")
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Mathematical predicate tokens in statement: {token_hits}")
    print(f"Verifier repo pending: {is_pending_verifier} ({ver['verifier_repo']})")
    print(f"Compute location: {ver['compute_runs_on']} (local={is_local_compute})")
    print(f"Tier-1 formal paired with disjunctive exact_numeric_verifier: {has_disjunctive_or}")


def demonstrate_numeric_vs_formal_gap() -> None:
    print("\n=== QUANTITATIVE SOUNDNESS GAP: EXACT NUMERIC CHECKS VS UNIVERSAL PROOF ===")

    # Case 1: Pell equation x^2 - 61*y^2 = 1
    # False universal claim: "For all y >= 1, 61*y^2 + 1 is not a square."
    pell_bound = 1_000_000
    pell_passes = 0
    for y in range(1, pell_bound + 1):
        if not is_square_exact(61 * y * y + 1):
            pell_passes += 1
    y_ce = 226_153_980
    x_ce = 1_766_319_049
    pell_ce_val = 61 * y_ce * y_ce + 1
    assert pell_ce_val == x_ce * x_ce
    print(
        f"[1] 61*y^2 + 1 non-square: exact check passes {pell_passes}/{pell_bound} "
        f"({100.0 * pell_passes / pell_bound:.1f}%) for 1 <= y <= {pell_bound:,}, "
        f"but FAILS at y={y_ce:,} (={x_ce:,}^2)"
    )

    # Case 2: Fermat numbers F_k = 2^(2^k) + 1
    # False universal claim: "For all k >= 0, F_k is prime."
    fermat_bound = 5
    fermat_passes = sum(1 for k in range(fermat_bound) if is_prime_exact((1 << (1 << k)) + 1))
    f5 = (1 << 32) + 1
    assert f5 == 641 * 6_700_417
    print(
        f"[2] Fermat F_k primality: exact check passes {fermat_passes}/{fermat_bound} "
        f"({100.0 * fermat_passes / fermat_bound:.1f}%) for 0 <= k <= 4, "
        f"but FAILS at k=5 (F_5={f5:,} = 641 * 6,700,417)"
    )

    # Case 3: Prime-generating polynomial Q(n) = n^2 - 79*n + 1601
    # False universal claim: "For all n >= 0, n^2 - 79*n + 1601 is prime."
    poly_bound = 80
    poly_passes = sum(1 for n in range(poly_bound) if is_prime_exact(n * n - 79 * n + 1601))
    q80 = 80 * 80 - 79 * 80 + 1601
    assert q80 == 41 * 41
    print(
        f"[3] n^2 - 79*n + 1601 primality: exact check passes {poly_passes}/{poly_bound} "
        f"({100.0 * poly_passes / poly_bound:.1f}%) for 0 <= n <= 79, "
        f"but FAILS at n=80 (Q(80)={q80} = 41^2)"
    )


if __name__ == "__main__":
    audit_spec()
    demonstrate_numeric_vs_formal_gap()
