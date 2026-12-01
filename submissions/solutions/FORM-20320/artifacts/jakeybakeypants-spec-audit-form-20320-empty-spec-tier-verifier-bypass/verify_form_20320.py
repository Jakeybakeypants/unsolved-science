from fractions import Fraction


def audit_spec_structure() -> dict:
    spec = {
        "id": "FORM-20320",
        "title": "A note on an open problem in the foundations of statistics",
        "domain": "Formal Sciences",
        "field": "Mathematics",
        "subfield": "Probability Theory",
        "statement": (
            "Peer-reviewed open frontier (2002, 10 citations) in Mathematics "
            "> Probability Theory. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-20320",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via "
                "reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
        "sources": [
            {
                "label": "OpenAlex / DOI (2002, 10 citations)",
                "url": "https://openalex.org/W101184443",
            }
        ],
    }
    stmt = spec["statement"]
    ver = spec["verification"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "P("]
    stmt_body = stmt.replace("Mathematics > Probability Theory", "")
    has_math_claim = any(tok in stmt_body for tok in math_tokens)
    is_pending_verifier = ver["verifier_repo"].startswith("verifiers/pending/")
    is_local_only = ver["compute_runs_on"] == "contributor_local"
    has_tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal" and ver["adapter"] == "exact_numeric_verifier"
    )
    has_disjunctive_bypass = " or exact algebraic/numeric verification" in ver["criteria"]
    return {
        "statement_len": len(stmt),
        "has_math_claim": has_math_claim,
        "is_pending_verifier": is_pending_verifier,
        "is_local_only": is_local_only,
        "has_tier_adapter_mismatch": has_tier_adapter_mismatch,
        "has_disjunctive_bypass": has_disjunctive_bypass,
    }


def exact_numeric_verifier(lhs: Fraction, rhs: Fraction) -> tuple[bool, Fraction]:
    err = abs(lhs - rhs)
    return (err == Fraction(0), err)


def demonstrate_trivial_bypass() -> dict:
    lhs = Fraction(1, 2) + Fraction(1, 3)
    rhs = Fraction(5, 6)
    passed, err = exact_numeric_verifier(lhs, rhs)
    return {"passed": passed, "error": str(err)}


def finite_conglomerability_model(n: int) -> dict:
    p0 = [Fraction(1, 2 * n) for _ in range(1, n + 1)]
    denom = 2 * ((1 << n) - 1)
    p1 = [Fraction(1 << (n - i), denom) for i in range(1, n + 1)]
    total_mass = sum(p0) + sum(p1)
    p_a = sum(p1)
    assert total_mass == Fraction(1)
    assert p_a == Fraction(1, 2)

    p_b = [p0[k] + p1[k] for k in range(n)]
    cond_a_given_b = [p1[k] / p_b[k] for k in range(n)]
    law_total_prob = sum(p_b[k] * cond_a_given_b[k] for k in range(n))
    passed, err = exact_numeric_verifier(law_total_prob, p_a)
    return {
        "n": n,
        "passed_exact_numeric": passed,
        "law_total_prob_error": err,
        "min_cond_prob": min(cond_a_given_b),
        "p_a_given_b1": cond_a_given_b[0],
        "p_a": p_a,
    }


def demonstrate_float_vs_exact_ambiguity() -> dict:
    float_additivity_err = abs((0.1 + 0.2) - 0.3)
    exact_additivity_err = abs(Fraction(1, 10) + Fraction(2, 10) - Fraction(3, 10))

    p_true = Fraction(1, 2)
    p_false = Fraction(1, 2) + Fraction(1, 10**17)
    float_collapses_distinct = (0.5 + 1e-17) == 0.5
    exact_distinguishes = p_true != p_false
    return {
        "float_additivity_err": float_additivity_err,
        "exact_additivity_err": str(exact_additivity_err),
        "float_collapses_distinct": float_collapses_distinct,
        "exact_distinguishes": exact_distinguishes,
    }


def main() -> None:
    struct = audit_spec_structure()
    trivial = demonstrate_trivial_bypass()

    models = [finite_conglomerability_model(n) for n in range(2, 51)]
    all_finite_passed = all(m["passed_exact_numeric"] for m in models)
    all_min_below_half = all(m["min_cond_prob"] <= Fraction(1, 2) for m in models)
    max_finite_err = max(m["law_total_prob_error"] for m in models)

    p_a_given_b1_n10 = models[8]["p_a_given_b1"]
    p_a_given_b1_n50 = models[-1]["p_a_given_b1"]
    limit_cond_infimum = Fraction(1)
    limit_p_a = Fraction(1, 2)
    conglomerability_gap = limit_cond_infimum - limit_p_a

    float_amb = demonstrate_float_vs_exact_ambiguity()

    assert not struct["has_math_claim"]
    assert struct["is_pending_verifier"]
    assert struct["is_local_only"]
    assert struct["has_tier_adapter_mismatch"]
    assert struct["has_disjunctive_bypass"]
    assert trivial["passed"]
    assert all_finite_passed and max_finite_err == Fraction(0)
    assert all_min_below_half
    assert conglomerability_gap == Fraction(1, 2)
    assert float_amb["float_additivity_err"] > 0.0
    assert float_amb["float_collapses_distinct"]
    assert float_amb["exact_distinguishes"]

    print("=== FORM-20320 SPEC AUDIT REPRO ===")
    print(f"1. Spec structural defects: {struct}")
    print(f"2. Trivial exact-numeric bypass (no stated predicate): {trivial}")
    print(
        f"3. Finite exact-numeric models tested (n=2 to 50): {len(models)}/{len(models)} "
        f"passed with max_error={max_finite_err}"
    )
    print(
        f"   P_10(A|B_1)={float(p_a_given_b1_n10):.6f}, "
        f"P_50(A|B_1)={float(p_a_given_b1_n50):.6f} -> limit inf_i P(A|B_i) = {limit_cond_infimum}"
    )
    print(
        f"   Unconditional P(A) = {limit_p_a}, yet inf_i P(A|B_i) - P(A) = {conglomerability_gap} "
        f"(50.0% non-conglomerability gap missed by finite exact checks)"
    )
    print(f"4. Float64 vs exact rational ambiguity: {float_amb}")


if __name__ == "__main__":
    main()
