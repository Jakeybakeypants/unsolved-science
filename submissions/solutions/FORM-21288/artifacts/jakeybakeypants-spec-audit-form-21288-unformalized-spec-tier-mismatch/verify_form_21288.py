import math
from fractions import Fraction


def audit_spec_structure() -> dict[str, object]:
    spec = {
        "id": "FORM-21288",
        "title": "On the open problem OQ.702",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
            "\u203a Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21288",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via "
                "reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
    }

    stmt = spec["statement"]
    ver = spec["verification"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture"]
    math_token_hits = sum(1 for tok in math_tokens if tok in stmt.lower())
    has_disjunctive_bypass = " or " in ver["criteria"].lower()
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
    )
    verifier_is_pending = ver["verifier_repo"].startswith("verifiers/pending/")
    local_only_compute = ver["compute_runs_on"] == "contributor_local"

    return {
        "statement_chars": len(stmt),
        "math_token_hits": math_token_hits,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "has_disjunctive_bypass": has_disjunctive_bypass,
        "verifier_is_pending": verifier_is_pending,
        "local_only_compute": local_only_compute,
    }


def repro_bounded_exact_numeric_bypass() -> None:
    # Demonstrates why allowing "exact algebraic/numeric verification with zero
    # approximation" as an alternative to a formal proof under tier1_formal is
    # mathematically unsound for universal claims in Geometry & Topology / math.
    # Test predicate: g(x) = ((x**2) - 2)**2 - delta > 0 for all real x.
    # Because sqrt(2) is irrational, |p**2 - 2*q**2| >= 1 for all integers p, q >= 1.
    # Thus for all rationals p/q with denominator q <= 100,
    # ((p/q)**2 - 2)**2 >= 1 / 100**4 = 1e-8.
    delta = Fraction(1, 10**9)
    max_q = 100
    tested = 0
    passed = 0
    min_val = None

    for q in range(1, max_q + 1):
        for p in range(q, 2 * q + 1):
            x = Fraction(p, q)
            val = (x * x - 2) ** 2 - delta
            tested += 1
            if val > 0:
                passed += 1
            if min_val is None or val < min_val:
                min_val = val

    # True counterexample at the 8th Pell convergent p/q = 577/408 (q > 100):
    cx = Fraction(577, 408)
    cx_val = (cx * cx - 2) ** 2 - delta

    print("[Exploit 1] Universal-claim bypass via finite exact-rational verification:")
    print(f"  Exact Fraction probes in [1, 2] with q <= {max_q}: {passed}/{tested} passed ({100.0 * passed / tested:.2f}%)")
    print(f"  Minimum observed value over all {tested} probes: {float(min_val):.3e} (> 0)")
    print(f"  Exact rational counterexample x = {cx}: g(x) = {float(cx_val):.3e} (< 0, FALSE globally)")


def repro_zero_approx_float_failure() -> None:
    # Demonstrates that "exact numeric verification with zero approximation"
    # fails even on elementary exact geometric identities under IEEE-754 float64,
    # because the spec does not define a symbolic/interval numeric representation.
    n_angles = 10000
    failures = 0
    max_err = 0.0
    for k in range(1, n_angles + 1):
        theta = k * (math.pi / n_angles)
        lhs = math.sin(theta) ** 2 + math.cos(theta) ** 2
        err = abs(lhs - 1.0)
        if err != 0.0:
            failures += 1
            if err > max_err:
                max_err = err

    print("[Exploit 2] Zero-approximation ambiguity on trigonometric identity sin^2 + cos^2 = 1:")
    print(f"  IEEE-754 float64 exact-equality failures: {failures}/{n_angles} ({100.0 * failures / n_angles:.2f}%)")
    print(f"  Max nonzero deviation from 1.0: {max_err:.3e}")


def main() -> None:
    audit = audit_spec_structure()
    print("=== FORM-21288 Specification Audit ===")
    for key, val in audit.items():
        print(f"  {key}: {val}")
    repro_bounded_exact_numeric_bypass()
    repro_zero_approx_float_failure()


if __name__ == "__main__":
    main()
