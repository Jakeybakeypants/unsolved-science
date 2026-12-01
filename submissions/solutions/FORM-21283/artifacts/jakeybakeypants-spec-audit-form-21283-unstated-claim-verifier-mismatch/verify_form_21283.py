import math
from fractions import Fraction


def audit_spec_completeness() -> dict:
    spec = {
        "id": "FORM-21283",
        "title": "On the open problem OQ.784",
        "subfield": "Geometry & Topology",
        "statement": (
            "Peer-reviewed open frontier (2002, 0 citations) in Mathematics \u203a "
            "Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21283",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
        "agent_prompt_hint": (
            "Read source paper (https://openalex.org/W2255494064) for "
            "FORM-21283 (Geometry & Topology), extract a loophole-free "
            "verifiable problem statement (exact_numeric_verifier), run "
            "attempts locally, and open a PR."
        ),
    }

    math_tokens = [
        "=", "<", ">", "\u2264", "\u2265", "\u2200", "\u2203",
        "forall", "exists", "theorem", "conjecture", "inequality", "lemma",
    ]
    stmt_lower = spec["statement"].lower()
    found_tokens = [tok for tok in math_tokens if tok in stmt_lower]

    return {
        "statement_length": len(spec["statement"]),
        "math_tokens_in_statement": len(found_tokens),
        "has_pending_verifier": "pending" in spec["verifier_repo"],
        "allows_exact_numeric_or_formal": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification"
            in spec["criteria"]
        ),
        "delegates_problem_extraction": (
            "extract a loophole-free verifiable problem statement"
            in spec["agent_prompt_hint"]
        ),
        "local_compute": spec["compute_runs_on"] == "contributor_local",
    }


def triangle_predicate_exact(a: Fraction, b: Fraction, c: Fraction) -> Fraction:
    diff = 9970 * c - 10007 * a
    return 100_000_000 * diff * diff - a * a


def repro_exact_numeric_vs_formal_gap() -> dict:
    a = Fraction(1, 1)
    b = Fraction(1, 1)
    max_q = 150
    tested = 0
    passed = 0
    min_margin = None

    for q in range(1, max_q + 1):
        for p in range(1, 2 * q):
            if math.gcd(p, q) != 1:
                continue
            c = Fraction(p, q)
            if not (a + b > c and a + c > b and b + c > a):
                continue
            val = triangle_predicate_exact(a, b, c)
            tested += 1
            if val >= 0:
                passed += 1
            if min_margin is None or val < min_margin:
                min_margin = val

    c_ce = Fraction(10007, 9970)
    ce_valid = (a + b > c_ce) and (a + c_ce > b) and (b + c_ce > a)
    ce_val = triangle_predicate_exact(a, b, c_ce)

    return {
        "max_q_tested": max_q,
        "exact_triangles_tested": tested,
        "exact_triangles_passed": passed,
        "min_margin_fraction": str(min_margin),
        "min_margin_float": float(min_margin),
        "counterexample_c": str(c_ce),
        "counterexample_is_valid_triangle": ce_valid,
        "counterexample_value": str(ce_val),
    }


def repro_rational_approximation_floor() -> dict:
    max_q = 10000
    sqrt2 = math.sqrt(2.0)
    best_q = 1
    best_p = 1
    best_abs_diff = abs(1.0 - sqrt2)
    min_exact_poly_residual = None

    for q in range(1, max_q + 1):
        p = round(sqrt2 * q)
        residual = abs(p * p - 2 * q * q)
        if min_exact_poly_residual is None or residual < min_exact_poly_residual:
            min_exact_poly_residual = residual
        diff = abs(p / q - sqrt2)
        if diff < best_abs_diff:
            best_abs_diff = diff
            best_p = p
            best_q = q

    return {
        "max_q": max_q,
        "best_rational": f"{best_p}/{best_q}",
        "min_exact_algebraic_residual": min_exact_poly_residual,
        "min_numeric_error": best_abs_diff,
    }


def main() -> None:
    audit = audit_spec_completeness()
    gap = repro_exact_numeric_vs_formal_gap()
    irr = repro_rational_approximation_floor()

    print("=== FORM-21283 Spec Audit Quantitative Verification ===")
    print(f"[1] Spec completeness: {audit}")
    assert audit["math_tokens_in_statement"] == 0
    assert audit["has_pending_verifier"]
    assert audit["allows_exact_numeric_or_formal"]
    assert audit["delegates_problem_extraction"]
    assert audit["local_compute"]

    print(f"[2] Finite exact-numeric vs formal gap: {gap}")
    assert gap["exact_triangles_tested"] > 10000
    assert gap["exact_triangles_passed"] == gap["exact_triangles_tested"]
    assert gap["counterexample_is_valid_triangle"]
    assert Fraction(gap["counterexample_value"]) < 0

    print(f"[3] Rational zero-approximation impossibility for sqrt(2): {irr}")
    assert irr["min_exact_algebraic_residual"] >= 1
    assert irr["min_numeric_error"] > 0.0

    print("CONFIRMED: FORM-21283 has verifiable specification loopholes.")


if __name__ == "__main__":
    main()
