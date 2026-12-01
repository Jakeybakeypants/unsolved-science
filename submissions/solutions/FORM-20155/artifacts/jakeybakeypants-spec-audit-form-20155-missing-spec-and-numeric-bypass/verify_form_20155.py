import math


SPEC = {
    "id": "FORM-20155",
    "title": "ON AN OPEN PROBLEM BY B. SROYSANG",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (2013, 28 citations) in Mathematics "
        "\u203a Number Theory. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20155",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def is_prime(k: int) -> bool:
    if k < 2:
        return False
    if k == 2:
        return True
    if k % 2 == 0:
        return False
    d = 3
    while d * d <= k:
        if k % d == 0:
            return False
        d += 2
    return True


def minimal_pell_solution(d: int) -> tuple[int, int]:
    a0 = math.isqrt(d)
    if a0 * a0 == d:
        raise ValueError("d must not be a square")
    m = 0
    den = 1
    a = a0
    p_prev, p_curr = 1, a0
    q_prev, q_curr = 0, 1
    while p_curr * p_curr - d * q_curr * q_curr != 1:
        m = den * a - m
        den = (d - m * m) // den
        a = (a0 + m) // den
        p_prev, p_curr = p_curr, a * p_curr + p_prev
        q_prev, q_curr = q_curr, a * q_curr + q_prev
    return p_curr, q_curr


def bounded_pell_search(d: int, max_y: int) -> list[tuple[int, int]]:
    hits = []
    for y in range(1, max_y + 1):
        rhs = d * y * y + 1
        x = math.isqrt(rhs)
        if x * x == rhs:
            hits.append((x, y))
    return hits


def bounded_exp_diophantine_search(
    base_a: int, base_b: int, max_exp: int
) -> list[tuple[int, int, int]]:
    sols = []
    for x in range(max_exp + 1):
        ax = pow(base_a, x)
        for y in range(max_exp + 1):
            val = ax + pow(base_b, y)
            z = math.isqrt(val)
            if z * z == val:
                sols.append((x, y, z))
    return sols


def main() -> None:
    print("=== FORM-20155 Specification Audit Proof ===")

    stmt = SPEC["statement"]
    verif = SPEC["verification"]
    has_equation_or_claim = any(
        tok in stmt.lower() for tok in ("=", "^", "+", "prove ", "conjecture", "equation")
    )
    has_pending_verifier = "pending" in verif["verifier_repo"]
    has_disjunctive_bypass = (
        verif["tier"] == "tier1_formal"
        and "or exact algebraic/numeric verification" in verif["criteria"]
        and verif["adapter"] == "exact_numeric_verifier"
    )

    print(
        f"1. Statement length: {len(stmt)} chars; contains concrete mathematical claim: {has_equation_or_claim}"
    )
    print(
        f"2. Verifier repo: {verif['verifier_repo']} (unimplemented pending placeholder: {has_pending_verifier})"
    )
    print(
        f"3. Tier/Adapter/Criteria mismatch (tier1_formal + exact_numeric_verifier bypass): {has_disjunctive_bypass}"
    )

    prime_hits = sum(1 for n in range(40) if is_prime(n * n + n + 41))
    counterexample_val = 40 * 40 + 40 + 41
    print(
        f"4. Bounded exact primality check (0 <= n <= 39) on n^2+n+41: "
        f"{prime_hits}/40 passed (100.0%), yet n=40 yields {counterexample_val} = 41^2 (composite)."
    )

    sols_5 = bounded_exp_diophantine_search(2, 17, 5)
    sols_6 = bounded_exp_diophantine_search(2, 17, 6)
    print(
        f"5. Exact integer search on 2^x + 17^y = z^2: "
        f"bound<=5 finds {len(sols_5)} solutions {sols_5}; "
        f"bound<=6 reveals additional solution {[s for s in sols_6 if s not in sols_5]}."
    )

    for d in (61, 109):
        bounded_hits = bounded_pell_search(d, 50000)
        x_min, y_min = minimal_pell_solution(d)
        assert x_min * x_min - d * y_min * y_min == 1
        print(
            f"6. Pell x^2 - {d}*y^2 = 1: exact search for 1 <= y <= 50000 finds {len(bounded_hits)} solutions, "
            f"falsely suggesting insolubility; true minimal exact solution has y = {y_min} ({len(str(y_min))} digits)."
        )


if __name__ == "__main__":
    main()
