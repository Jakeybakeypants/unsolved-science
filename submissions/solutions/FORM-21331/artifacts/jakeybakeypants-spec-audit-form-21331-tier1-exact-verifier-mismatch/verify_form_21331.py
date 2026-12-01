from fractions import Fraction
import math


SPEC = {
    "id": "FORM-21331",
    "title": "On the open problem OQ. 516",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics "
        "> Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21331",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
}


def audit_spec_structure(spec: dict) -> dict:
    v = spec["verification"]
    stmt = spec["statement"]
    has_math_predicate = any(ch in stmt for ch in "=<>+-*/^")
    uses_or_bypass = " or " in v["criteria"].lower()
    is_pending_verifier = "pending" in v["verifier_repo"].lower()
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )
    return {
        "has_math_predicate": has_math_predicate,
        "uses_or_bypass": uses_or_bypass,
        "is_pending_verifier": is_pending_verifier,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "statement_length": len(stmt),
    }


def g_exact(x: Fraction, eps: Fraction) -> Fraction:
    diff = x * x - 2
    return diff * diff - eps


def demonstrate_exact_numeric_bypass() -> None:
    audit = audit_spec_structure(SPEC)
    print("=== FORM-21331 Spec Audit ===")
    for k, val in audit.items():
        print(f"  {k}: {val}")

    eps = Fraction(1, 200_000_000)
    tested = 0
    passed = 0
    min_val = None

    for q in range(1, 101):
        for p in range(q, 2 * q + 1):
            if math.gcd(p, q) != 1:
                continue
            x = Fraction(p, q)
            val = g_exact(x, eps)
            tested += 1
            if val >= 0:
                passed += 1
            if min_val is None or val < min_val:
                min_val = val

    counterexample = Fraction(239, 169)
    counter_val = g_exact(counterexample, eps)

    assert tested > 3000
    assert passed == tested
    assert min_val > 0
    assert counter_val < 0

    print("\n=== Quantitative Tier/Adapter Mismatch Proof ===")
    print(f"  Exact rational points tested (q <= 100 in [1, 2]): {tested}")
    print(
        f"  Exact checks passed (zero approximation): {passed}/{tested} "
        f"({100.0 * passed / tested:.2f}%)"
    )
    print(f"  Minimum exact value on grid: {min_val} (~{float(min_val):.3e} > 0)")
    print(
        f"  Exact counterexample x* = {counterexample}: "
        f"g(x*) = {counter_val} (~{float(counter_val):.3e} < 0)"
    )
    print(
        "  Conclusion: exact_numeric_verifier passes 100% while universal "
        "tier1_formal claim is FALSE."
    )


if __name__ == "__main__":
    demonstrate_exact_numeric_bypass()
