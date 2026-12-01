import json
import math

SPEC = {
    "id": "FORM-21737",
    "title": "Some unsolved problems in number theory",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Number Theory",
    "statement": (
        "Peer-reviewed open frontier (1997, 0 citations) in Mathematics \u203a "
        "Number Theory. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21737",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "agent_prompt_hint": (
        "Read source paper (https://doi.org/10.1007/bf02836044) for FORM-21737 "
        "(Number Theory), extract a loophole-free verifiable problem statement "
        "(exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


def solve_pell(d: int) -> tuple[int, int]:
    a0 = math.isqrt(d)
    m, k, a = 0, 1, a0
    p_prev, p = 1, a0
    q_prev, q = 0, 1
    while p * p - d * q * q != 1:
        m = k * a - m
        k = (d - m * m) // k
        a = (a0 + m) // k
        p_prev, p = p, a * p + p_prev
        q_prev, q = q, a * q + q_prev
    return p, q


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def main() -> None:
    print("=== FORM-21737 Specification Audit Repro ===")

    ver = SPEC["verification"]
    criteria_lower = ver["criteria"].lower()
    has_disjunctive_bypass = (
        ver["tier"] == "tier1_formal"
        and " or " in criteria_lower
        and "exact algebraic/numeric verification" in criteria_lower
    )
    adapter_tier_mismatch = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
    )
    verifier_missing = ver["verifier_repo"].startswith("verifiers/pending/")
    self_selected_target = (
        "some unsolved problems" in SPEC["title"].lower()
        and "extract a loophole-free" in SPEC["agent_prompt_hint"].lower()
    )
    math_tokens = sum(
        1 for ch in SPEC["statement"] if ch in "=<>+-*/^\u2200\u2203\u2208\u2115\u2124\u211a\u211d"
    )

    print("\n[1] Spec Contract Checks:")
    print(f"  - Math symbols/quantifiers in statement: {math_tokens} (boilerplate only)")
    print(f"  - Plural/unanchored target & contributor-extracted prompt: {self_selected_target}")
    print(f"  - Pending/unimplemented verifier_repo: {verifier_missing} ({ver['verifier_repo']})")
    print(f"  - Compute location: {ver['compute_runs_on']} (no independent server check)")
    print(f"  - Tier/adapter mismatch (tier1_formal vs exact_numeric_verifier): {adapter_tier_mismatch}")
    print(f"  - Disjunctive formal-proof bypass in criteria: {has_disjunctive_bypass}")

    horizon = 100_000
    false_pass_count = 0
    for n in range(1, horizon + 1):
        val = 991 * n * n + 1
        r = math.isqrt(val)
        if r * r != val:
            false_pass_count += 1

    x1, y1 = solve_pell(991)
    assert x1 * x1 - 991 * y1 * y1 == 1

    euler_pass = 0
    for n in range(0, 40):
        if is_prime(n * n + n + 41):
            euler_pass += 1
    euler_fail_val = 40 * 40 + 40 + 41
    assert euler_fail_val == 41 * 41

    fermat_pass = 0
    for k in range(0, 5):
        if is_prime((1 << (1 << k)) + 1):
            fermat_pass += 1
    f5 = (1 << 32) + 1
    assert f5 == 641 * 6700417

    print("\n[2] Quantitative Quantifier-Collapse Proof (Exact Integer Arithmetic, Zero Approximation):")
    print(
        f"  - Claim A (991*n^2 + 1 != k^2 for all n>=1): "
        f"{false_pass_count}/{horizon} exact checks pass ({100.0 * false_pass_count / horizon:.2f}%)"
    )
    print(
        f"    Yet minimal counterexample exists at n = {y1} "
        f"(digits={len(str(y1))}), where 991*n^2 + 1 == {x1}^2 (exact)"
    )
    print(
        f"  - Claim B (n^2 + n + 41 prime for all n>=0): "
        f"{euler_pass}/40 exact checks pass (100.00%), fails at n=40 ({euler_fail_val} = 41^2)"
    )
    print(
        f"  - Claim C (2^(2^n) + 1 prime for all n>=0): "
        f"{fermat_pass}/5 exact checks pass (100.00%), fails at n=5 ({f5} = 641 * 6700417)"
    )

    assert has_disjunctive_bypass
    assert adapter_tier_mismatch
    assert verifier_missing
    assert self_selected_target
    assert false_pass_count == horizon
    assert y1 > horizon

    summary_metrics = {
        "problem_id": SPEC["id"],
        "statement_math_symbols": math_tokens,
        "tier_adapter_mismatch": adapter_tier_mismatch,
        "disjunctive_bypass": has_disjunctive_bypass,
        "verifier_pending": verifier_missing,
        "exact_numeric_false_positive_rate_claim_A": false_pass_count / horizon,
        "claim_A_checked_horizon": horizon,
        "claim_A_minimal_counterexample_digits": len(str(y1)),
    }
    print("\n[3] Machine-Readable Audit Summary:")
    print(json.dumps(summary_metrics, indent=2))


if __name__ == "__main__":
    main()
