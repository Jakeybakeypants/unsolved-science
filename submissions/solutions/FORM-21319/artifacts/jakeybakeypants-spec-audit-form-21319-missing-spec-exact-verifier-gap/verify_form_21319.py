import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21319",
    "title": "On the open problem OQ. 588",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21319",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "agent_prompt_hint": (
        "Read source paper (https://openalex.org/W2520705612) for FORM-21319 "
        "(Geometry & Topology), extract a loophole-free verifiable problem "
        "statement (exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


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


def audit_specification_gaps() -> dict:
    stmt = SPEC["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "OQ. 588", "theorem", "lemma"]
    present_tokens = [tok for tok in math_tokens if tok in stmt]
    is_pending_verifier = "pending/" in SPEC["verification"]["verifier_repo"]
    has_disjunctive_criteria = " or " in SPEC["verification"]["criteria"].lower()
    tier_adapter_mismatch = (
        SPEC["verification"]["tier"] == "tier1_formal"
        and SPEC["verification"]["adapter"] == "exact_numeric_verifier"
    )
    return {
        "math_tokens_in_statement": len(present_tokens),
        "is_pending_verifier": is_pending_verifier,
        "has_disjunctive_criteria": has_disjunctive_criteria,
        "tier_adapter_mismatch": tier_adapter_mismatch,
    }


def demo_self_specification_exploit() -> dict:
    # Because statement omits OQ. 588 and agent_prompt_hint asks the solver to
    # extract the verifiable problem, any trivial exact identity passes with 0 error.
    max_err_identity = Fraction(0)
    cases = 0
    for a in range(-20, 21):
        for b in range(-20, 21):
            lhs = Fraction(a * a - b * b, 1)
            rhs = Fraction(a - b, 1) * Fraction(a + b, 1)
            err = abs(lhs - rhs)
            if err > max_err_identity:
                max_err_identity = err
            cases += 1
    return {"exact_cases_tested": cases, "max_abs_error": str(max_err_identity)}


def demo_exact_numeric_false_positives() -> dict:
    # 1. Geometry/combinatorial topology (Moser's circle division):
    #    Conjecture: R(n) = 2^(n-1) vs true R(n) = C(n,4) + C(n,2) + 1.
    moser_prefix = list(range(1, 6))
    moser_matches = sum(
        1 for n in moser_prefix if 2 ** (n - 1) == (math.comb(n, 4) + math.comb(n, 2) + 1)
    )
    n_fail_moser = 6
    pred_6 = 2 ** (n_fail_moser - 1)
    true_6 = math.comb(n_fail_moser, 4) + math.comb(n_fail_moser, 2) + 1
    pred_20 = 2 ** 19
    true_20 = math.comb(20, 4) + math.comb(20, 2) + 1
    rel_err_20 = (pred_20 - true_20) / true_20

    # 2. Exact integer primality check (Euler's n^2 + n + 41):
    euler_prefix = list(range(0, 40))
    euler_matches = sum(1 for n in euler_prefix if is_prime(n * n + n + 41))
    euler_fail_val = 40 * 40 + 40 + 41

    # 3. Exact rational sum bound: sum_{k=1}^n 1/(2k-1) < 2.
    partial = Fraction(0)
    odd_harmonic_matches = 0
    for k in range(1, 8):
        partial += Fraction(1, 2 * k - 1)
        if partial < 2:
            odd_harmonic_matches += 1
    partial_at_7 = partial
    partial_at_8 = partial + Fraction(1, 15)

    return {
        "moser_prefix_pass": f"{moser_matches}/{len(moser_prefix)}",
        "moser_n6_pred_vs_true": (pred_6, true_6),
        "moser_n20_pred_vs_true": (pred_20, true_20),
        "moser_n20_rel_error_pct": round(rel_err_20 * 100.0, 2),
        "euler_prefix_pass": f"{euler_matches}/{len(euler_prefix)}",
        "euler_n40_composite": (euler_fail_val, is_prime(euler_fail_val)),
        "odd_harmonic_prefix_pass": f"{odd_harmonic_matches}/7",
        "odd_harmonic_n7_exact": str(partial_at_7),
        "odd_harmonic_n8_exact": str(partial_at_8),
    }


def main() -> None:
    gaps = audit_specification_gaps()
    self_spec = demo_self_specification_exploit()
    false_pos = demo_exact_numeric_false_positives()

    print("=== FORM-21319 Spec Audit Quantitative Proof ===")
    print(f"[1] Statement mathematical tokens present: {gaps['math_tokens_in_statement']}")
    print(f"[1] Pending verifier repo: {gaps['is_pending_verifier']}")
    print(f"[1] Tier/Adapter mismatch (tier1_formal vs exact_numeric_verifier): {gaps['tier_adapter_mismatch']}")
    print(f"[1] Disjunctive criteria ('Formal proof OR exact numeric'): {gaps['has_disjunctive_criteria']}")
    print(
        f"[2] Self-specification tautology: {self_spec['exact_cases_tested']} exact rational "
        f"checks passed with max_abs_error={self_spec['max_abs_error']}"
    )
    print(
        f"[3a] False universal claim (Moser circle): {false_pos['moser_prefix_pass']} exact "
        f"matches (error=0) for n=1 to 5; fails at n=6 {false_pos['moser_n6_pred_vs_true']}; "
        f"n=20 rel_error={false_pos['moser_n20_rel_error_pct']}% "
        f"{false_pos['moser_n20_pred_vs_true']}"
    )
    print(
        f"[3b] False universal claim (Euler n^2+n+41 prime): {false_pos['euler_prefix_pass']} "
        f"exact matches for n=0 to 39; fails at n=40 with composite "
        f"{false_pos['euler_n40_composite'][0]} (is_prime={false_pos['euler_n40_composite'][1]})"
    )
    print(
        f"[3c] False universal bound (odd harmonic < 2): {false_pos['odd_harmonic_prefix_pass']} "
        f"exact rational matches (n=7: {false_pos['odd_harmonic_n7_exact']} < 2); "
        f"fails at n=8 ({false_pos['odd_harmonic_n8_exact']} > 2)"
    )


if __name__ == "__main__":
    main()
