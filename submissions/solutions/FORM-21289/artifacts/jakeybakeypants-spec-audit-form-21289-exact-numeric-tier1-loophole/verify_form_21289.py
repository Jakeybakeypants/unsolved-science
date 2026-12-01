import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21289",
    "title": "On the open problem OQ.709",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification_tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21289",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
    "compute_runs_on": "contributor_local",
}


def audit_spec_completeness(spec: dict) -> dict:
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    stmt_body = spec["statement"].replace("Mathematics > Geometry & Topology", "")
    has_math_predicate = any(tok in stmt_body.lower() for tok in math_tokens)
    is_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    allows_numeric_fallback = " or " in spec["criteria"].lower()
    return {
        "has_math_predicate": has_math_predicate,
        "is_pending_verifier": is_pending_verifier,
        "allows_numeric_fallback": allows_numeric_fallback,
        "is_local_only": spec["compute_runs_on"] == "contributor_local",
    }


def demonstrate_universal_vs_exact_numeric_gap(bound: int = 300) -> dict:
    pow4 = [i ** 4 for i in range(bound + 1)]
    pair_sums = set()
    for a in range(1, bound + 1):
        a4 = pow4[a]
        for b in range(a, bound + 1):
            pair_sums.add(a4 + pow4[b])

    counterexamples_in_bound = 0
    for d in range(2, bound + 1):
        d4 = pow4[d]
        for c in range(1, d):
            if (d4 - pow4[c]) in pair_sums:
                counterexamples_in_bound += 1

    tuples_covered = math.comb(bound, 4)

    # Exact integer counterexample (Frye, 1988) outside bound=300
    a_ce, b_ce, c_ce, d_ce = 95800, 217519, 414560, 422481
    lhs = a_ce ** 4 + b_ce ** 4 + c_ce ** 4
    rhs = d_ce ** 4
    assert lhs == rhs

    return {
        "bound": bound,
        "tuples_covered": tuples_covered,
        "pass_rate_in_bound": 1.0 if counterexamples_in_bound == 0 else 0.0,
        "exact_counterexample_diff": lhs - rhs,
        "counterexample": (a_ce, b_ce, c_ce, d_ce),
    }


def demonstrate_geometry_zero_approx_dilemma() -> dict:
    a_f, b_f, c_f = 1e8, 1e8, 1e-8
    s_f = (a_f + b_f + c_f) / 2.0
    heron_float = math.sqrt(max(0.0, s_f * (s_f - a_f) * (s_f - b_f) * (s_f - c_f)))

    a_ex = Fraction(10 ** 8)
    b_ex = Fraction(10 ** 8)
    c_ex = Fraction(1, 10 ** 8)
    s_ex = (a_ex + b_ex + c_ex) / 2
    area_sq_exact = s_ex * (s_ex - a_ex) * (s_ex - b_ex) * (s_ex - c_ex)
    area_true = math.sqrt(float(area_sq_exact))
    rel_error_float = abs(heron_float - area_true) / area_true

    sqrt2_sq_err = abs((math.sqrt(2.0) ** 2) - 2.0)

    return {
        "heron_float64": heron_float,
        "area_sq_exact": str(area_sq_exact),
        "area_true_approx": area_true,
        "float64_rel_error": rel_error_float,
        "sqrt2_sq_exact_error": sqrt2_sq_err,
    }


def main() -> None:
    completeness = audit_spec_completeness(SPEC)
    gap = demonstrate_universal_vs_exact_numeric_gap(bound=300)
    geom = demonstrate_geometry_zero_approx_dilemma()

    print("=== FORM-21289 Spec Audit Repro ===")
    print(f"1. Missing mathematical predicate in statement: {not completeness['has_math_predicate']}")
    print(f"   Pending verifier repo: {completeness['is_pending_verifier']} ({SPEC['verifier_repo']})")
    print(f"   Local-only compute: {completeness['is_local_only']}")
    print(f"   Criteria allows non-formal fallback ('or'): {completeness['allows_numeric_fallback']}")
    print(
        f"2. Universal-vs-Numeric Gap: exact integer check passed {gap['tuples_covered']:,} "
        f"4-tuples (bound<={gap['bound']}) at {gap['pass_rate_in_bound']*100:.1f}% pass rate, "
        f"yet counterexample {gap['counterexample']} has exact diff = {gap['exact_counterexample_diff']}."
    )
    print(
        f"3. Geometry Zero-Approx Dilemma: float64 Heron area = {geom['heron_float64']:.6f} vs "
        f"true area ~ {geom['area_true_approx']:.6f} (relative error = {geom['float64_rel_error']*100:.1f}%); "
        f"(sqrt(2))^2 - 2 exact diff = {geom['sqrt2_sq_exact_error']:.3e}."
    )


if __name__ == "__main__":
    main()
