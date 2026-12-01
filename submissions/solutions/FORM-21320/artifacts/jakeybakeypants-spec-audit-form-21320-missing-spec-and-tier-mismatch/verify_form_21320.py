import json
from fractions import Fraction
from math import gcd

SPEC = {
    "id": "FORM-21320",
    "title": "On the open problem OQ. 593",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21320",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_structure() -> dict:
    stmt = SPEC["statement"]
    verif = SPEC["verification"]
    criteria = verif["criteria"]

    math_tokens = ["forall", "exists", "=", "<", ">", "OQ. 593", "manifold", "triangle", "theorem"]
    found_tokens = [tok for tok in math_tokens if tok in stmt]

    has_disjunctive_bypass = " or " in criteria.lower()
    verifier_is_pending = "pending" in verif["verifier_repo"]
    local_only = verif["compute_runs_on"] == "contributor_local"
    tier_adapter_mismatch = (
        verif["tier"] == "tier1_formal"
        and verif["adapter"] == "exact_numeric_verifier"
    )

    return {
        "statement_length_chars": len(stmt),
        "math_predicate_tokens_in_statement": len(found_tokens),
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "criteria_has_or_bypass": has_disjunctive_bypass,
        "verifier_is_pending": verifier_is_pending,
        "contributor_local_execution": local_only,
    }


# Exact rational polynomial demonstrating why exact_numeric_verifier
# (finite zero-approximation checks) cannot certify tier1_formal truth.
SCALE_X = Fraction(97, 137)
SCALE_Y = Fraction(149, 211)
EPS = Fraction(1, 10**8)


def poly_value(x: Fraction, y: Fraction) -> Fraction:
    u = SCALE_X * x
    v = SCALE_Y * y
    u2 = u * u
    v2 = v * v
    return u2 * u2 * v2 + u2 * v2 * v2 - (Fraction(3) + EPS) * u2 * v2 + Fraction(1)


def run_exact_numeric_bypass_demo() -> dict:
    # 1. Exhaustive exact integer grid [-25, 25]^2 (2,601 exact points)
    int_points = [
        (Fraction(ix), Fraction(iy))
        for ix in range(-25, 26)
        for iy in range(-25, 26)
    ]
    int_min = min(poly_value(x, y) for x, y in int_points)
    int_pass = sum(1 for x, y in int_points if poly_value(x, y) >= 0)

    # 2. Exhaustive reduced positive rationals in (0, 3) with denominator <= 10
    rationals = sorted(
        {
            Fraction(p, q)
            for q in range(1, 11)
            for p in range(1, 3 * q)
            if gcd(p, q) == 1
        }
    )
    rat_pairs = [(x, y) for x in rationals for y in rationals]
    rat_min = min(poly_value(x, y) for x, y in rat_pairs)
    rat_pass = sum(1 for x, y in rat_pairs if poly_value(x, y) >= 0)

    # 3. Exact rational counterexample proving universal claim is FALSE
    cx = Fraction(137, 97)
    cy = Fraction(211, 149)
    counter_val = poly_value(cx, cy)

    return {
        "integer_tests": len(int_points),
        "integer_exact_passes": int_pass,
        "integer_min_exact_value": float(int_min),
        "rational_tests": len(rat_pairs),
        "rational_exact_passes": rat_pass,
        "rational_min_exact_value": float(rat_min),
        "counterexample_x": str(cx),
        "counterexample_y": str(cy),
        "counterexample_exact_value": str(counter_val),
        "universal_claim_is_false": counter_val < 0,
    }


if __name__ == "__main__":
    audit = audit_spec_structure()
    bypass = run_exact_numeric_bypass_demo()
    total_tests = bypass["integer_tests"] + bypass["rational_tests"]
    total_passes = bypass["integer_exact_passes"] + bypass["rational_exact_passes"]
    pass_rate = 100.0 * total_passes / total_tests

    print("=== FORM-21320 SPEC AUDIT ===")
    print(json.dumps({"spec_audit": audit, "exact_numeric_bypass": bypass}, indent=2))
    print(
        f"Summary: {total_passes}/{total_tests} ({pass_rate:.2f}%) exact zero-approximation "
        f"checks passed (0 float rounding), yet universal truth is FALSE at "
        f"({bypass['counterexample_x']}, {bypass['counterexample_y']}) -> "
        f"{bypass['counterexample_exact_value']}."
    )
