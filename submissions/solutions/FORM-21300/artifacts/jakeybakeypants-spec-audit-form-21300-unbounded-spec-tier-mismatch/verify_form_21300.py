from fractions import Fraction


def audit_spec_completeness() -> dict:
    spec = {
        "id": "FORM-21300",
        "title": "An upper and lower bounds of an open problem",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Number Theory",
        "statement": (
            "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
            "Number Theory. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21300",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via "
            "reproducible PR."
        ),
    }
    math_tokens = ["=", "<", ">", "<=", ">=", "forall", "exists", "sum", "prod", "pi("]
    combined_text = (spec["title"] + " " + spec["statement"]).lower()
    found_math_tokens = [tok for tok in math_tokens if tok in combined_text]
    is_pending_verifier = "pending/" in spec["verifier_repo"]
    uses_disjunctive_or = " or " in spec["criteria"].lower()
    return {
        "found_math_tokens": found_math_tokens,
        "is_pending_verifier": is_pending_verifier,
        "uses_disjunctive_or": uses_disjunctive_or,
        "title_word_count": len(spec["title"].split()),
        "statement_word_count": len(spec["statement"].split()),
    }


def demonstrate_trivial_bound_gaming(limit: int = 1000) -> dict:
    vacuous_lower = Fraction(0, 1)
    vacuous_upper = Fraction(10**50, 1)
    passed = 0
    for n in range(1, limit + 1):
        val = Fraction(1, n)
        if vacuous_lower <= val <= vacuous_upper:
            passed += 1
    return {
        "tested_points": limit,
        "exact_passes": passed,
        "pass_rate_pct": 100.0 * passed / limit,
        "gap_width": str(vacuous_upper - vacuous_lower),
    }


def demonstrate_adapter_tier_mismatch(max_n: int = 30030) -> dict:
    phi = list(range(max_n + 1))
    for i in range(2, max_n + 1):
        if phi[i] == i:
            for j in range(i, max_n + 1, i):
                phi[j] -= phi[j] // i

    prefix_limit = max_n - 1
    prefix_passes = sum(1 for n in range(1, prefix_limit + 1) if 5 * phi[n] > n)
    counterexample_val = Fraction(phi[max_n], max_n)
    bound = Fraction(1, 5)
    fails_at_primorial = counterexample_val <= bound

    polya_limit = 50000
    omega_parity = [0] * (polya_limit + 1)
    is_prime = [True] * (polya_limit + 1)
    for p in range(2, polya_limit + 1):
        if is_prime[p]:
            pk = p
            while pk <= polya_limit:
                for mult in range(pk, polya_limit + 1, pk):
                    omega_parity[mult] ^= 1
                    if pk == p and mult > p:
                        is_prime[mult] = False
                pk *= p

    running_sum = 0
    polya_passes = 0
    polya_max = -polya_limit
    for x in range(1, polya_limit + 1):
        lam = -1 if omega_parity[x] else 1
        running_sum += lam
        if x >= 2:
            if running_sum <= 0:
                polya_passes += 1
            if running_sum > polya_max:
                polya_max = running_sum

    return {
        "totient_prefix_tested": prefix_limit,
        "totient_prefix_passes": prefix_passes,
        "totient_counterexample_n": max_n,
        "totient_ratio_at_counterexample": str(counterexample_val),
        "totient_bound": str(bound),
        "totient_counterexample_violates": fails_at_primorial,
        "polya_prefix_tested": polya_limit - 1,
        "polya_prefix_passes": polya_passes,
        "polya_max_partial_sum": polya_max,
    }


def main() -> None:
    spec_audit = audit_spec_completeness()
    trivial_gaming = demonstrate_trivial_bound_gaming()
    mismatch = demonstrate_adapter_tier_mismatch()

    print("=== FORM-21300 Spec Audit Quantitative Proof ===")
    print("1. Missing Mathematical Specification:")
    print(f"   - Math/quantifier tokens in title+statement: {len(spec_audit['found_math_tokens'])}")
    print(f"   - Verifier pending flag: {spec_audit['is_pending_verifier']}")
    print(f"   - Criteria disjunctive bypass ('or'): {spec_audit['uses_disjunctive_or']}")
    print("2. Unboundedness / Trivial-Bound Reward Hacking:")
    print(
        f"   - Vacuous bounds [0, 10^50] exact passes: "
        f"{trivial_gaming['exact_passes']}/{trivial_gaming['tested_points']} "
        f"({trivial_gaming['pass_rate_pct']:.2f}%)"
    )
    print("3. tier1_formal vs exact_numeric_verifier Mismatch:")
    print(
        f"   - False bound phi(n)/n > 1/5 passes {mismatch['totient_prefix_passes']}/"
        f"{mismatch['totient_prefix_tested']} exact rational checks (100.00%) "
        f"before failing at n={mismatch['totient_counterexample_n']} "
        f"(phi(n)/n = {mismatch['totient_ratio_at_counterexample']} <= {mismatch['totient_bound']})"
    )
    print(
        f"   - Disproved Polya conjecture sum(lambda(k)) <= 0 (x>=2) passes "
        f"{mismatch['polya_prefix_passes']}/{mismatch['polya_prefix_tested']} "
        f"exact integer checks (100.00%, max={mismatch['polya_max_partial_sum']})"
    )


if __name__ == "__main__":
    main()
