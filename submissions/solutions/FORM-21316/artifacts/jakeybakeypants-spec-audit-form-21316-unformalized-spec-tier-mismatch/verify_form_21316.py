import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21316",
    "title": "On the open problem OQ. 482, II",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21316",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
}


def audit_spec_completeness() -> dict:
    pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")
    has_oq_482_definition = "=" in SPEC["statement"] or "forall" in SPEC["statement"].lower()
    allows_numeric_fallback = "or exact algebraic/numeric verification" in SPEC["criteria"]
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier"
    )
    return {
        "pending_verifier": pending_verifier,
        "has_oq_482_definition": has_oq_482_definition,
        "allows_numeric_fallback": allows_numeric_fallback,
        "tier_adapter_mismatch": tier_adapter_mismatch,
    }


def prove_discrete_geometry_false_positive() -> dict:
    """Exact integer verification passes on n=1..5 for Moser's circle claim, fails at n=6."""
    def actual_regions(n: int) -> int:
        return math.comb(n, 4) + math.comb(n, 2) + 1

    def conjectured_regions(n: int) -> int:
        return 2 ** (n - 1)

    passed = []
    for n in range(1, 6):
        r_act = actual_regions(n)
        r_conj = conjectured_regions(n)
        assert r_act == r_conj
        passed.append((n, r_act))

    n_fail = 6
    r_act_6 = actual_regions(n_fail)
    r_conj_6 = conjectured_regions(n_fail)
    return {
        "exact_integer_passes": len(passed),
        "passed_cases": passed,
        "counterexample_n": n_fail,
        "actual_regions": r_act_6,
        "conjectured_regions": r_conj_6,
    }


def prove_rational_exact_verifier_false_positive() -> dict:
    """Exact Fraction check passes all reduced p/q in [1, 2] with q <= 150, fails at 577/408."""
    eps = Fraction(1, 10**10)

    def poly(x: Fraction) -> Fraction:
        return (x * x - 2) ** 2 - eps

    checked = 0
    min_val = None
    for q in range(1, 151):
        for p in range(q, 2 * q + 1):
            if math.gcd(p, q) == 1:
                val = poly(Fraction(p, q))
                checked += 1
                if min_val is None or val < min_val:
                    min_val = val
                assert val > 0

    counterexample = Fraction(577, 408)
    ce_val = poly(counterexample)
    assert ce_val < 0
    return {
        "exact_rational_passes": checked,
        "min_tested_value_float": float(min_val),
        "counterexample_fraction": str(counterexample),
        "counterexample_value_float": float(ce_val),
    }


def main() -> None:
    completeness = audit_spec_completeness()
    moser = prove_discrete_geometry_false_positive()
    rational = prove_rational_exact_verifier_false_positive()
    print("=== FORM-21316 Spec Audit Repro ===")
    print("1. Spec metadata audit:", completeness)
    print(
        f"2. Discrete geometry false-positive (exact integer check): "
        f"{moser['exact_integer_passes']}/5 exact passes; "
        f"fails at n={moser['counterexample_n']} "
        f"({moser['actual_regions']} != {moser['conjectured_regions']})"
    )
    print(
        f"3. Real inequality false-positive (exact Fraction check, zero approximation): "
        f"{rational['exact_rational_passes']} consecutive exact passes for q<=150 "
        f"(min={rational['min_tested_value_float']:.3e} > 0); "
        f"fails at x={rational['counterexample_fraction']} "
        f"(value={rational['counterexample_value_float']:.3e} < 0)"
    )


if __name__ == "__main__":
    main()
