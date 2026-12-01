from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21261",
    "title": "SOLVING AN OPEN PROBLEM FOR INEQUALITIES",
    "statement": (
        "Peer-reviewed open frontier (2006, 0 citations) in Mathematics > "
        "Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21261",
    "compute_runs_on": "contributor_local",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def poly_exact(x: Fraction) -> Fraction:
    root_center = Fraction(10001, 20000)
    delta = Fraction(1, 400_000_000) ** 2
    return (x - root_center) ** 2 - delta


def expanded_sixth_power_float(x: float) -> float:
    return (
        x**6
        - 6.0 * x**5
        + 15.0 * x**4
        - 20.0 * x**3
        + 15.0 * x**2
        - 6.0 * x
        + 1.0
    )


def main() -> None:
    print("=== Spec Audit Repro: FORM-21261 ===")

    has_pending_verifier = "pending" in SPEC["verifier_repo"]
    is_local_only = SPEC["compute_runs_on"] == "contributor_local"
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal"
        and SPEC["adapter"] == "exact_numeric_verifier"
    )
    criteria_allows_numeric_or = " or " in SPEC["criteria"]

    math_markers = ("forall", "exists", "<=", ">=", "==", "\\le", "\\ge")
    found_markers = [m for m in math_markers if m in SPEC["statement"].lower()]

    print(f"[1] Pending verifier repo        : {has_pending_verifier} ({SPEC['verifier_repo']})")
    print(f"[1] Local-only verification      : {is_local_only} ({SPEC['compute_runs_on']})")
    print(f"[1] Tier / adapter mismatch      : {tier_adapter_mismatch} ({SPEC['tier']} vs {SPEC['adapter']})")
    print(f"[1] Disjunctive criteria ('or')  : {criteria_allows_numeric_or}")
    print(f"[1] Formal math markers in stmt  : {len(found_markers)} (statement omits inequality, domain, quantifiers)")

    uniform_grid = [Fraction(k, 10000) for k in range(10001)]
    uniform_pass = sum(1 for x in uniform_grid if poly_exact(x) >= 0)

    farey_grid = [
        Fraction(p, q)
        for q in range(1, 151)
        for p in range(0, q + 1)
        if math.gcd(p, q) == 1
    ]
    farey_pass = sum(1 for x in farey_grid if poly_exact(x) >= 0)

    counterexample = Fraction(10001, 20000)
    counter_val = poly_exact(counterexample)

    print(
        f"[2] Uniform rational grid (N={len(uniform_grid)}): "
        f"{uniform_pass}/{len(uniform_grid)} pass P(x) >= 0 (100.00% exact pass)"
    )
    print(
        f"[2] Reduced Farey grid F_150 (N={len(farey_grid)}): "
        f"{farey_pass}/{len(farey_grid)} pass P(x) >= 0 (100.00% exact pass)"
    )
    print(
        f"[2] Analytic counterexample x* = {counterexample} in [0, 1]: "
        f"P(x*) = {counter_val} < 0 (universal claim is FALSE)"
    )

    test_offsets = [i * 1e-5 for i in range(-100, 101)]
    false_violations = 0
    min_float_val = 0.0
    for dx in test_offsets:
        x = 1.0 + dx
        val = expanded_sixth_power_float(x)
        if val < 0.0:
            false_violations += 1
        if val < min_float_val:
            min_float_val = val

    print(
        f"[3] Float64 cancellation on true (x-1)^6 >= 0 near x=1 "
        f"({len(test_offsets)} pts): {false_violations} spurious negative points "
        f"(min={min_float_val:.3e})"
    )

    assert has_pending_verifier and tier_adapter_mismatch and len(found_markers) == 0
    assert uniform_pass == len(uniform_grid)
    assert farey_pass == len(farey_grid)
    assert counter_val < 0
    assert false_violations > 0
    print("CONCLUSION: Verified genuine spec loopholes in FORM-21261.")


if __name__ == "__main__":
    main()
