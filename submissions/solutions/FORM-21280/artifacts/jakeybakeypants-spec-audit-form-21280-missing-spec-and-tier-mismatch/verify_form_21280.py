import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21280",
    "title": "On the open problem OQ.780",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics "
        "> Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21280",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
        "verification with zero approximation, submitted via reproducible PR."
    ),
    "compute_runs_on": "contributor_local",
    "source_url": "https://doi.org/10.5555/607048.607156",
}


def audit_metadata(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">=", "<=", "forall", "exists", "sum", "int"]
    stmt_no_crumb = stmt.replace("Mathematics > Geometry", "Mathematics and Geometry")
    math_hits = sum(1 for tok in math_tokens if tok in stmt_no_crumb)
    doi_part = spec["source_url"].split("doi.org/")[-1]
    doi_prefix = doi_part.split("/")[0]
    return {
        "statement_chars": len(stmt),
        "math_token_hits": math_hits,
        "doi_prefix": doi_prefix,
        "is_synthetic_10_5555_prefix": doi_prefix == "10.5555",
        "verifier_pending": spec["verifier_repo"].startswith("verifiers/pending/"),
        "has_or_downgrade_in_criteria": " or " in spec["criteria"].lower(),
    }


def moser_circle_regions_true(n: int) -> int:
    return math.comb(n, 4) + math.comb(n, 2) + 1


def moser_circle_regions_false_claim(n: int) -> int:
    return 2 ** (n - 1)


def audit_exact_numeric_bypass() -> dict:
    passed_prefix = 0
    max_err_prefix = Fraction(0)
    for n in range(1, 6):
        err = abs(
            Fraction(moser_circle_regions_false_claim(n))
            - Fraction(moser_circle_regions_true(n))
        )
        if err == 0:
            passed_prefix += 1
        if err > max_err_prefix:
            max_err_prefix = err

    counterexample_n = 6
    err_at_6 = abs(
        Fraction(moser_circle_regions_false_claim(counterexample_n))
        - Fraction(moser_circle_regions_true(counterexample_n))
    )

    k_points = 20
    exact_passes = 0
    for x in range(1, k_points + 1):
        prod_term = math.prod(x - j for j in range(1, k_points + 1))
        f_forged = Fraction(x * x + prod_term)
        f_true = Fraction(x * x)
        if f_forged - f_true == 0:
            exact_passes += 1

    x_out = k_points + 1
    out_of_sample_err = abs(
        Fraction(x_out * x_out + math.prod(x_out - j for j in range(1, k_points + 1)))
        - Fraction(x_out * x_out)
    )

    return {
        "moser_tested": 5,
        "moser_exact_passes": passed_prefix,
        "moser_prefix_max_err": max_err_prefix,
        "moser_counterexample_n": counterexample_n,
        "moser_err_at_6": err_at_6,
        "k_points": k_points,
        "forged_exact_passes": exact_passes,
        "out_of_sample_x": x_out,
        "out_of_sample_err": out_of_sample_err,
    }


def main() -> None:
    meta = audit_metadata(SPEC)
    bypass = audit_exact_numeric_bypass()

    print("=== FORM-21280 Specification Audit ===")
    print(f"Problem ID           : {SPEC['id']} ({SPEC['title']})")
    print(f"Statement length     : {meta['statement_chars']} chars")
    print(f"Math operators found : {meta['math_token_hits']} (purely generic boilerplate)")
    print(f"DOI prefix           : {meta['doi_prefix']} (synthetic placeholder: {meta['is_synthetic_10_5555_prefix']})")
    print(f"Verifier repo        : {SPEC['verifier_repo']} (pending: {meta['verifier_pending']})")
    print(f"Tier / Adapter       : {SPEC['tier']} / {SPEC['adapter']}")
    print(f"Disjunctive criteria : {meta['has_or_downgrade_in_criteria']} ('Formal proof or exact numeric')")
    print()
    print("--- Quantitative Proof: Exact Numeric Verification != Tier-1 Formal ---")
    print(
        f"[1] Moser's circle false claim (2^(n-1)): "
        f"{bypass['moser_exact_passes']}/{bypass['moser_tested']} exact passes "
        f"(max exact error = {bypass['moser_prefix_max_err']}), "
        f"fails at n={bypass['moser_counterexample_n']} with exact error = {bypass['moser_err_at_6']}"
    )
    print(
        f"[2] Forged polynomial identity on K={bypass['k_points']} integers: "
        f"{bypass['forged_exact_passes']}/{bypass['k_points']} exact passes "
        f"(max exact error = 0), diverges at x={bypass['out_of_sample_x']} "
        f"by {bypass['out_of_sample_err']}"
    )
    print()
    print("CONCLUSION: FORM-21280 has no formal problem statement, relies on a pending verifier")
    print("and synthetic 10.5555 DOI, and allows bypassing tier1_formal proofs via finite exact checks.")


if __name__ == "__main__":
    main()
