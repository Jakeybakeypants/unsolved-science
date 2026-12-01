import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21342",
    "title": "On the open problem OQ. 487",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "openalex_topic_ids": ["T12504"],
    "statement": "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21342",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_structure() -> None:
    v = SPEC["verification"]
    tier_mismatch = v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    pending_verifier = "pending" in v["verifier_repo"]
    local_only = v["compute_runs_on"] == "contributor_local"
    disjunctive_criteria = " or " in v["criteria"].lower()
    has_math_tokens = any(sym in SPEC["statement"] for sym in ("=", "<", ">", "\\forall", "\\exists"))
    print("[1] Spec Structural Audit (FORM-21342)")
    print(f"  tier vs adapter mismatch (tier1_formal vs exact_numeric_verifier): {tier_mismatch}")
    print(f"  verifier_repo unpinned/pending: {pending_verifier} ({v['verifier_repo']})")
    print(f"  compute_runs_on contributor_local: {local_only}")
    print(f"  disjunctive 'Formal proof ... or exact numeric' loophole: {disjunctive_criteria}")
    print(f"  statement contains explicit mathematical predicates: {has_math_tokens}")


def demo_rational_exact_verifier_false_positive() -> None:
    """Exact rational arithmetic (zero approximation) passes 100% on a false universal claim."""
    def claim_poly(x: Fraction) -> Fraction:
        return Fraction(10**8) * (113 * x - 355) ** 2 - 1

    total = 0
    passed = 0
    min_val = None
    for q in range(1, 61):
        for p in range(0, 5 * q + 1):
            if math.gcd(p, q) == 1:
                val = claim_poly(Fraction(p, q))
                total += 1
                if val >= 0:
                    passed += 1
                if min_val is None or val < min_val:
                    min_val = val

    counterexample = Fraction(355, 113)
    ce_val = claim_poly(counterexample)
    print("\n[2] Soundness Gap: Zero-Approximation Exact Fraction Check vs Universal Proof")
    print(f"  Test claim: forall x >= 0, 10^8*(113*x - 355)^2 - 1 >= 0")
    print(f"  Reduced rationals in [0, 5] with denom 1 to 60 tested: {total}")
    print(f"  Exact pass rate (zero approximation): {passed}/{total} ({100.0 * passed / total:.2f}%)")
    print(f"  Minimum observed value on tested grid: {float(min_val):.2f} (> 0)")
    print(f"  True universal status: FALSE at x = {counterexample}, value = {ce_val}")


def demo_discrete_geometry_false_positive() -> None:
    """Moser circle chord regions R(n) vs false 2^(n-1) conjecture."""
    def true_regions(n: int) -> int:
        return math.comb(n, 4) + math.comb(n, 2) + 1

    def false_conjecture(n: int) -> int:
        return 2 ** (n - 1)

    bounded_matches = sum(1 for n in range(1, 6) if true_regions(n) == false_conjecture(n))
    print("\n[3] Discrete Geometry Example (Moser Circle Chord Regions)")
    print(f"  Exact integer checks for n = 1 to 5: {bounded_matches}/5 passed (100.00%, 0 error)")
    print(f"  Fails at n = 6: true R(6) = {true_regions(6)} != conjectured {false_conjecture(6)}")


def demo_zero_approx_float_contradiction() -> None:
    """Naive zero-approximation numeric checks fail true Geometry & Topology identities."""
    checks = [
        ("(sqrt(2))^2 - 2", math.sqrt(2.0) ** 2 - 2.0),
        ("sin(pi) - 0", math.sin(math.pi)),
        ("cos(pi/2) - 0", math.cos(math.pi / 2.0)),
    ]
    failures = sum(1 for _, err in checks if err != 0.0)
    print("\n[4] Transcendental/Irrational Geometry Observables under Zero-Approximation")
    for name, err in checks:
        print(f"  {name}: IEEE-754 residual = {err:.3e} (exact zero == {err == 0.0})")
    print(f"  True geometric identities rejected by strict zero-approx float check: {failures}/{len(checks)}")


if __name__ == "__main__":
    audit_spec_structure()
    demo_rational_exact_verifier_false_positive()
    demo_discrete_geometry_false_positive()
    demo_zero_approx_float_contradiction()
