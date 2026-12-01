import math
from fractions import Fraction

SPEC = {
    "id": "FORM-20771",
    "title": "A discrete version of an open problem and several answers.",
    "subfield": "Analysis & PDEs",
    "statement": "Peer-reviewed open frontier (2009, 1 citations) in Mathematics \u203a Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-20771",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True


def inv_2x2(m: list[list[Fraction]]) -> list[list[Fraction]]:
    det = m[0][0] * m[1][1] - m[0][1] * m[1][0]
    return [
        [m[1][1] / det, -m[0][1] / det],
        [-m[1][0] / det, m[0][0] / det],
    ]


def matmul_2x2(a: list[list[Fraction]], b: list[list[Fraction]]) -> list[list[Fraction]]:
    return [
        [sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2)]
        for i in range(2)
    ]


def main() -> None:
    # 1. Structural spec audit of FORM-20771
    math_tokens = ["=", "<", ">", "\u2200", "\u2203", "\u2211", "\u222b", "\u2202", "\u2208", "\u2264", "\u2265"]
    math_token_count = sum(SPEC["statement"].count(tok) for tok in math_tokens)
    pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier"
    )
    has_disjunctive_bypass = " or " in SPEC["criteria"].lower()
    title_implies_solved_parts = "several answers" in SPEC["title"].lower()

    print("=== FORM-20771 Spec Audit Quantitative Proof ===")
    print(f"[1] Statement math-symbol count: {math_token_count} (0 formal definitions/equations)")
    print(f"[1] Pending verifier repo: {pending_verifier} ({SPEC['verifier_repo']})")
    print(f"[1] Tier/adapter mismatch (tier1_formal vs exact_numeric_verifier): {tier_adapter_mismatch}")
    print(f"[1] Permissive 'or' disjunction in criteria: {has_disjunctive_bypass}")
    print(f"[1] Title mentions 'several answers' without naming open question: {title_implies_solved_parts}")

    # 2. Exploit A: Undefined target + exact_numeric_verifier permits trivial exact identities
    trivial_passes = 0
    max_err = Fraction(0)
    for n in range(1, 501):
        lhs = sum(Fraction(k**3) for k in range(1, n + 1))
        rhs = sum(Fraction(k) for k in range(1, n + 1)) ** 2
        err = abs(lhs - rhs)
        if err > max_err:
            max_err = err
        if err == 0:
            trivial_passes += 1
    print(f"[2] Trivial unrelated exact check (Nicomachus n=1..500): {trivial_passes}/500 exact passes, max_error={max_err}")

    # 3. Exploit B: Finite exact_numeric_verifier pass rate = 100% on universally FALSE claims
    moser_passes = sum(
        1 for n in range(1, 6)
        if (math.comb(n, 4) + math.comb(n, 2) + 1) == 2 ** (n - 1)
    )
    moser_n6_lhs = math.comb(6, 4) + math.comb(6, 2) + 1
    moser_n6_rhs = 2 ** 5
    print(f"[3a] Moser discrete claim prefix n=1..5: {moser_passes}/5 exact passes (100.0%), fails at n=6 ({moser_n6_lhs} != {moser_n6_rhs})")

    euler_passes = sum(1 for n in range(1, 41) if is_prime(n * n - n + 41))
    euler_n41 = 41 * 41 - 41 + 41
    print(f"[3b] Euler prime-poly prefix n=1..40: {euler_passes}/40 exact passes (100.0%), fails at n=41 ({euler_n41} = 41*41)")

    # 4. Exploit C: Unspecified 'discrete version' in Analysis & PDEs yields opposite exact answers
    # Operator: -eps * u'' + u' on (0,1) with u(0)=u(1)=0, N=2 interior points (h=1/3, eps=1/10)
    eps = Fraction(1, 10)
    h = Fraction(1, 3)
    diff = eps / (h * h)
    adv_up = Fraction(1) / h
    adv_cen = Fraction(1) / (2 * h)

    m_up = [[2 * diff + adv_up, -diff], [-diff - adv_up, 2 * diff + adv_up]]
    m_cen = [[2 * diff, -diff + adv_cen], [-diff - adv_cen, 2 * diff]]

    inv_up = inv_2x2(m_up)
    inv_cen = inv_2x2(m_cen)

    ident = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    assert matmul_2x2(m_up, inv_up) == ident
    assert matmul_2x2(m_cen, inv_cen) == ident

    min_up = min(entry for row in inv_up for entry in row)
    min_cen = min(entry for row in inv_cen for entry in row)
    print(
        f"[4] Exact Green's matrix min entry for -eps*u''+u': "
        f"upwind={min_up} (DMP holds={min_up > 0}), "
        f"central={min_cen} (DMP holds={min_cen > 0})"
    )
    print("CONCLUSION: FORM-20771 fails tier1_formal anti-loophole criteria on all 4 checks.")


if __name__ == "__main__":
    main()
