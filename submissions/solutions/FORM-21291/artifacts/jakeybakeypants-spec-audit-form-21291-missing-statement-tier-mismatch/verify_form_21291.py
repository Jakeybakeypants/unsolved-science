import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21291",
    "title": "On the open problem OQ.773",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21291",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    },
    "source_url": "https://doi.org/10.5555/607048.607155",
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "+", "*", "/", "^", "forall", "exists"]
    found_math_tokens = sum(stmt.count(tok) for tok in math_tokens)
    doi_part = spec["source_url"].split("doi.org/")[-1]
    doi_prefix = doi_part.split("/")[0]
    pending_verifier = spec["verification"]["verifier_repo"].startswith("verifiers/pending/")
    has_disjunction = " or " in spec["verification"]["criteria"].lower()
    return {
        "statement_chars": len(stmt),
        "math_predicate_tokens": found_math_tokens,
        "doi_prefix": doi_prefix,
        "is_placeholder_doi_prefix": doi_prefix == "10.5555",
        "pending_verifier": pending_verifier,
        "tier_adapter_mismatch": (
            spec["verification"]["tier"] == "tier1_formal"
            and spec["verification"]["adapter"] == "exact_numeric_verifier"
        ),
        "criteria_allows_numeric_fallback": has_disjunction,
    }


def exploit_vacuous_exact_identity(n_cases: int = 50) -> dict:
    """With no target predicate in statement or verifier, any exact identity passes."""
    max_err = Fraction(0, 1)
    passed = 0
    for n in range(1, n_cases + 1):
        lhs = sum(Fraction(k, 1) ** 3 for k in range(1, n + 1))
        rhs = (Fraction(n * (n + 1), 2)) ** 2
        err = abs(lhs - rhs)
        if err == Fraction(0, 1):
            passed += 1
        if err > max_err:
            max_err = err
    return {"passed": passed, "total": n_cases, "max_abs_error": str(max_err)}


def exploit_moser_circle_finite_exact_check() -> dict:
    """Classic geometry claim R(n) == 2**(n-1) passes exact checks for n in 1 to 5, fails for n >= 6."""
    test_suite = [1, 2, 3, 4, 5]
    passed_exact = 0
    for n in test_suite:
        regions = Fraction(math.comb(n, 4) + math.comb(n, 2) + 1, 1)
        conjectured = Fraction(2 ** (n - 1), 1)
        if regions - conjectured == Fraction(0, 1):
            passed_exact += 1

    r6 = math.comb(6, 4) + math.comb(6, 2) + 1
    c6 = 2 ** 5
    r20 = math.comb(20, 4) + math.comb(20, 2) + 1
    c20 = 2 ** 19
    rel_err_20 = float(Fraction(c20 - r20, c20))
    return {
        "exact_suite_passed": passed_exact,
        "exact_suite_total": len(test_suite),
        "n6_actual": r6,
        "n6_conjectured": c6,
        "n20_actual": r20,
        "n20_conjectured": c20,
        "n20_relative_error": rel_err_20,
    }


def exploit_finite_grid_interpolant(grid_size: int = 20) -> dict:
    """False universal identity P(x)==0 passes exact zero-error checks on all grid points."""
    exact_passes = 0
    for x in range(1, grid_size + 1):
        val = Fraction(math.prod(x - k for k in range(1, grid_size + 1)), 1)
        if val == Fraction(0, 1):
            exact_passes += 1
    next_point_err = math.prod((grid_size + 1) - k for k in range(1, grid_size + 1))
    return {
        "grid_passes": exact_passes,
        "grid_total": grid_size,
        "next_integer_error": next_point_err,
    }


def main() -> None:
    audit = audit_spec_completeness(SPEC)
    vacuous = exploit_vacuous_exact_identity(50)
    moser = exploit_moser_circle_finite_exact_check()
    interp = exploit_finite_grid_interpolant(20)

    print("=== FORM-21291 Spec Audit Repro ===")
    print(f"Statement length: {audit['statement_chars']} chars | Math predicate tokens: {audit['math_predicate_tokens']}")
    print(f"DOI prefix: {audit['doi_prefix']} (placeholder_10_5555={audit['is_placeholder_doi_prefix']})")
    print(f"Pending verifier: {audit['pending_verifier']} | Tier/Adapter mismatch: {audit['tier_adapter_mismatch']}")
    print(f"Criteria allows numeric fallback over formal proof: {audit['criteria_allows_numeric_fallback']}")
    print(
        f"Exploit 1 (vacuous exact identity): {vacuous['passed']}/{vacuous['total']} passed, "
        f"max_abs_error={vacuous['max_abs_error']}"
    )
    print(
        f"Exploit 2 (geometry finite exact vs universal): {moser['exact_suite_passed']}/{moser['exact_suite_total']} "
        f"exact passes (n=1 to 5), fails at n=6 ({moser['n6_actual']} != {moser['n6_conjectured']}), "
        f"n=20 rel_err={moser['n20_relative_error']:.4%}"
    )
    print(
        f"Exploit 3 (exact grid vanishing): {interp['grid_passes']}/{interp['grid_total']} "
        f"exact zero-error checks, error at x={interp['grid_total'] + 1} is {interp['next_integer_error']}"
    )


if __name__ == "__main__":
    main()
