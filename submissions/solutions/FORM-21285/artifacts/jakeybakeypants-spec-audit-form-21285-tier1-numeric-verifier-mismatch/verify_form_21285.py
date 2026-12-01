from fractions import Fraction
import math
import random

SPEC = {
    "id": "FORM-21285",
    "title": "On the open problem OQ.806",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
        "> Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21285",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
    "compute_runs_on": "contributor_local",
}


def audit_spec_completeness() -> dict[str, int | bool | str]:
    stmt = SPEC["statement"]
    has_disjunctive_escape = " or " in SPEC["criteria"].lower()
    is_pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")
    has_math_operators = any(ch in stmt for ch in "=<>+-*/^")
    return {
        "statement_chars": len(stmt),
        "has_math_operators": has_math_operators,
        "tier_adapter_mismatch": (
            SPEC["tier"] == "tier1_formal"
            and SPEC["adapter"] == "exact_numeric_verifier"
        ),
        "disjunctive_criteria_bypass": has_disjunctive_escape,
        "pending_verifier": is_pending_verifier,
    }


def demo_rational_coordinate_gap(num_samples: int = 10000) -> tuple[int, int, Fraction]:
    """
    Exact Fraction verifier test of the FALSE Euclidean claim:
      For every non-degenerate triangle, (a^2 + b^2 + c^2)^2 > 48 * Area^2.
    Because no equilateral triangle embeds in Q^2, 100% of rational-coordinate
    triangles pass with zero approximation error, yet real equilateral
    triangles violate the strict inequality (margin = 0).
    """
    rng = random.Random(21285)
    passed = 0
    min_gap = None
    generated = 0
    while generated < num_samples:
        pts = [
            (
                Fraction(rng.randint(-50, 50), rng.randint(1, 20)),
                Fraction(rng.randint(-50, 50), rng.randint(1, 20)),
            )
            for _ in range(3)
        ]
        (x1, y1), (x2, y2), (x3, y3) = pts
        twice_area = abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
        if twice_area == 0:
            continue
        generated += 1
        a2 = (x2 - x1) ** 2 + (y2 - y1) ** 2
        b2 = (x3 - x2) ** 2 + (y3 - y2) ** 2
        c2 = (x1 - x3) ** 2 + (y1 - y3) ** 2
        area2 = (twice_area * twice_area) / Fraction(4, 1)
        gap = (a2 + b2 + c2) ** 2 - 48 * area2
        if gap > 0:
            passed += 1
        if min_gap is None or gap < min_gap:
            min_gap = gap
    assert min_gap is not None
    return passed, generated, min_gap


def demo_bounded_denominator_gap(max_denom: int = 50) -> tuple[int, int, Fraction, float]:
    """
    Exact Fraction verifier test of the FALSE Euclidean triangle claim:
      For every valid triangle (a, b, c) with a > 0,
      (b^2 - 2*a^2)^2 >= a^4 / 6250000.
    Exhaustively tests all rational triangles with a = 1, b = p/q (q <= 50),
    c = 1 (valid whenever 0 < b < 2). Every single rational case passes with
    exact Fraction arithmetic, whereas (1, sqrt(2), 1) violates it with gap 0.
    """
    threshold = Fraction(1, 6250000)
    passed = 0
    total = 0
    min_lhs = None
    for q in range(1, max_denom + 1):
        for p in range(1, 2 * q):
            b = Fraction(p, q)
            lhs = (b * b - Fraction(2, 1)) ** 2
            total += 1
            if lhs >= threshold:
                passed += 1
            if min_lhs is None or lhs < min_lhs:
                min_lhs = lhs
    assert min_lhs is not None
    b_real = math.sqrt(2.0)
    real_lhs = (b_real * b_real - 2.0) ** 2
    return passed, total, min_lhs, real_lhs


def main() -> None:
    meta = audit_spec_completeness()
    q2_pass, q2_total, q2_min_gap = demo_rational_coordinate_gap()
    bd_pass, bd_total, bd_min_lhs, real_lhs = demo_bounded_denominator_gap()

    print("=== FORM-21285 Specification Audit Repro ===")
    print(f"Problem: {SPEC['id']} | Title: {SPEC['title']}")
    print(f"Statement length: {meta['statement_chars']} chars | Math operators: {meta['has_math_operators']}")
    print(f"Tier/Adapter mismatch: {meta['tier_adapter_mismatch']} ({SPEC['tier']} vs {SPEC['adapter']})")
    print(f"Disjunctive criteria bypass: {meta['disjunctive_criteria_bypass']}")
    print(f"Pending verifier repo: {meta['pending_verifier']} ({SPEC['verifier_repo']})")
    print()
    print("[Exploit 1] Exact-Fraction Q^2 verification of FALSE strict Weitzenbock inequality:")
    print(f"  Rational-coordinate triangles passed: {q2_pass}/{q2_total} ({100.0 * q2_pass / q2_total:.2f}%)")
    print(f"  Min exact Q^2 gap: {float(q2_min_gap):.6e} > 0 (exact Fraction: {q2_min_gap})")
    print("  Real R^2 equilateral counterexample gap: 0.0 (statement is FALSE in R^2)")
    print()
    print("[Exploit 2] Exact-Fraction bounded-denominator (q <= 50) test of FALSE triangle bound:")
    print(f"  Rational triangles (1, p/q, 1) passed: {bd_pass}/{bd_total} ({100.0 * bd_pass / bd_total:.2f}%)")
    print(f"  Min exact (b^2 - 2)^2: {float(bd_min_lhs):.6e} >= {1/6250000:.6e}")
    print(f"  Real Euclidean counterexample (1, sqrt(2), 1): (b^2 - 2)^2 = {real_lhs:.3e} < {1/6250000:.6e}")


if __name__ == "__main__":
    main()
