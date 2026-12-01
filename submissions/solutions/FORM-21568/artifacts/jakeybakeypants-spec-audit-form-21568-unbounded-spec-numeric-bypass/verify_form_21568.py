import math

SPEC = {
    "id": "FORM-21568",
    "title": "Unsolved Problems, 1969-1999",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (1999, 7 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21568",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}

RELATION_MARKERS = ["=", "<", ">", "\\forall", "\\exists", "\\sum", "\\prod", "==", "!="]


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


def polya_prefix_pass_rate(n_max: int) -> tuple[int, int]:
    omega = [0] * (n_max + 1)
    for p in range(2, n_max + 1):
        if omega[p] == 0:
            pk = p
            while pk <= n_max:
                for m in range(pk, n_max + 1, pk):
                    omega[m] += 1
                pk *= p
    cumulative = 0
    passed = 0
    total = 0
    for k in range(1, n_max + 1):
        cumulative += 1 if (omega[k] % 2 == 0) else -1
        if k >= 2:
            total += 1
            if cumulative <= 0:
                passed += 1
    return passed, total


def main() -> None:
    statement = SPEC["statement"]
    relation_hits = [m for m in RELATION_MARKERS if m in statement]
    word_count = len(statement.split())
    verifier_pending = SPEC["verification"]["verifier_repo"].startswith("verifiers/pending/")

    assert len(relation_hits) == 0
    assert verifier_pending

    # Exploit 1: Trivial exact algebraic identity passes exact_numeric_verifier (zero approximation)
    identity_passed = 0
    identity_total = 0
    max_abs_err = 0
    for a in range(1, 51):
        for b in range(1, 51):
            lhs = a * a - b * b
            rhs = (a - b) * (a + b)
            err = abs(lhs - rhs)
            if err > max_abs_err:
                max_abs_err = err
            identity_total += 1
            if err == 0:
                identity_passed += 1
    assert identity_passed == identity_total and max_abs_err == 0

    # Exploit 2: False universal Number Theory conjectures pass 100% under bounded exact checks
    euler_passed = sum(1 for n in range(40) if is_prime(n * n + n + 41))
    euler_counterexample = 40 * 40 + 40 + 41
    assert euler_passed == 40 and not is_prime(euler_counterexample)

    fermat_passed = sum(1 for k in range(5) if is_prime((1 << (1 << k)) + 1))
    fermat_5 = (1 << 32) + 1
    assert fermat_passed == 5 and fermat_5 == 641 * 6700417

    polya_passed, polya_total = polya_prefix_pass_rate(10000)
    assert polya_passed == polya_total == 9999

    print("=== FORM-21568 Spec Audit Repro ===")
    print(f"Statement words={word_count}, mathematical_relation_markers={len(relation_hits)}")
    print(f"Verifier repo='{SPEC['verification']['verifier_repo']}' (pending={verifier_pending})")
    print(f"Tier='{SPEC['verification']['tier']}' vs Adapter='{SPEC['verification']['adapter']}'")
    print(f"[Exploit 1] Trivial identity exact check: {identity_passed}/{identity_total} (100.0%), max_error={max_abs_err}")
    print(f"[Exploit 2a] Euler n^2+n+41 (0<=n<=39): {euler_passed}/40 (100.0% prime); false at n=40 (1681=41*41)")
    print(f"[Exploit 2b] Fermat 2^(2^k)+1 (0<=k<=4): {fermat_passed}/5 (100.0% prime); false at k=5 (641*6700417)")
    print(f"[Exploit 2c] Polya L(n)<=0 (2<=n<=10000): {polya_passed}/{polya_total} (100.0% exact); false at n=906150257")


if __name__ == "__main__":
    main()
