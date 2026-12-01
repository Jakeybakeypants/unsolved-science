import time


def poly_div_exact(num: list[int], den: list[int]) -> list[int]:
    """Exact polynomial division in Z[x] assuming monic divisor den."""
    rem = list(num)
    deg_d = len(den) - 1
    if den[deg_d] != 1:
        raise ValueError("Divisor must be monic")
    quot_len = len(rem) - deg_d
    if quot_len <= 0:
        raise ValueError("Numerator degree smaller than divisor")
    quot = [0] * quot_len
    for k in range(quot_len - 1, -1, -1):
        coeff = rem[k + deg_d]
        if coeff != 0:
            quot[k] = coeff
            for j in range(deg_d + 1):
                rem[k + j] -= coeff * den[j]
    if any(c != 0 for c in rem):
        raise ValueError("Non-zero remainder in exact division")
    while len(quot) > 1 and quot[-1] == 0:
        quot.pop()
    return quot


def compute_cyclotomic_up_to(limit: int) -> dict[int, list[int]]:
    phi: dict[int, list[int]] = {}
    for n in range(1, limit + 1):
        cur = [-1] + [0] * (n - 1) + [1]
        for d in range(1, n):
            if n % d == 0:
                cur = poly_div_exact(cur, phi[d])
        phi[n] = cur
    return phi


def main() -> None:
    t0 = time.perf_counter()

    spec = {
        "id": "FORM-20906",
        "title": (
            "Conjectures and Open Problems in the Ic Topos: "
            "Ramification, K-Theory, and Discrete Geometrization"
        ),
        "statement": (
            "Peer-reviewed open frontier (2026, 0 citations) in Mathematics "
            "\u203a Algebra. Ready for anti-loophole formalization, benchmarking, "
            "or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-20906",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via "
                "reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
        "agent_prompt_hint": (
            "Read source paper (https://doi.org/10.68366/f2sz6r03) for "
            "FORM-20906 (Algebra), extract a loophole-free verifiable "
            "problem statement (exact_numeric_verifier), run attempts "
            "locally, and open a PR."
        ),
    }

    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "K_", "Topos"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt)
    verif = spec["verification"]
    criteria_lower = verif["criteria"].lower()

    has_pending_verifier = "pending" in verif["verifier_repo"].lower()
    has_or_bypass = " or " in criteria_lower
    has_local_compute = verif["compute_runs_on"] == "contributor_local"
    tier_adapter_mismatch = (
        verif["tier"] == "tier1_formal"
        and verif["adapter"] == "exact_numeric_verifier"
    )
    delegates_problem_def = (
        "extract a loophole-free verifiable problem statement"
        in spec["agent_prompt_hint"]
    )

    print("=== FORM-20906 Spec Audit ===")
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Mathematical symbol/quantifier hits in statement: {math_token_hits}")
    print(f"Plural multi-topic title: {'Conjectures' in spec['title']}")
    print(f"Pending verifier repo: {has_pending_verifier} ({verif['verifier_repo']})")
    print(f"Tier vs adapter mismatch (tier1_formal vs exact_numeric_verifier): {tier_adapter_mismatch}")
    print(f"Disjunctive criteria bypass ('or exact algebraic/numeric'): {has_or_bypass}")
    print(f"Verifier compute location: {verif['compute_runs_on']} (local={has_local_compute})")
    print(f"Solver defines problem statement (agent_prompt_hint): {delegates_problem_def}")

    limit = 105
    phi = compute_cyclotomic_up_to(limit)
    max_abs_by_n = {n: max(abs(c) for c in coeffs) for n, coeffs in phi.items()}

    bounded_passes = sum(1 for n in range(1, 105) if max_abs_by_n[n] <= 1)
    bounded_total = 104
    counterexample_n = 105
    c7 = phi[counterexample_n][7]
    c41 = phi[counterexample_n][41]
    deg_105 = len(phi[counterexample_n]) - 1

    print("\n=== Exact-Numeric vs Tier-1 Formal Soundness Gap ===")
    print(
        f"Exact Z[x] check (max |coeff(Phi_n)| <= 1) for 1 <= n <= 104: "
        f"{bounded_passes}/{bounded_total} passed (100.00% exact, 0 approx error)"
    )
    print(
        f"First counterexample at n={counterexample_n} (3*5*7, deg={deg_105}): "
        f"max |coeff| = {max_abs_by_n[counterexample_n]}, "
        f"coeff(x^7) = {c7}, coeff(x^41) = {c41}"
    )

    elapsed = time.perf_counter() - t0
    print(f"\nAudit completed in {elapsed:.4f}s")

    assert math_token_hits == 0
    assert has_pending_verifier and tier_adapter_mismatch and has_or_bypass
    assert bounded_passes == bounded_total
    assert c7 == -2 and c41 == -2


if __name__ == "__main__":
    main()
