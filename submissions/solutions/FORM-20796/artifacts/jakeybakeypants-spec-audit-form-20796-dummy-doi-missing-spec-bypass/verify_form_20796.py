from fractions import Fraction
import math

SPEC = {
    "id": "FORM-20796",
    "title": "A solution to the open problem OQ. 339 of Mihly Bencze",
    "subfield": "Analysis & PDEs",
    "status": "open",
    "statement": (
        "Peer-reviewed open frontier (2001, 1 citations) in Mathematics > "
        "Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-20796",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
    "source_url": "https://doi.org/10.5555/501655.501723",
}


def poly_mismatch(x: Fraction, n: int) -> Fraction:
    val = Fraction(1)
    for k in range(1, n + 1):
        val *= x - Fraction(k)
    return val


def main() -> None:
    title_claims_solved = "solution to the open problem" in SPEC["title"].lower()
    uses_dummy_doi = "/10.5555/" in SPEC["source_url"]
    pending_verifier = SPEC["verifier_repo"].startswith("verifiers/pending/")
    has_oq_spec = any(
        tok in SPEC["statement"] for tok in ("=", "<=", ">=", "forall", "exists", "OQ. 339")
    )

    print("=== FORM-20796 Specification Audit ===")
    print(f"1. Title describes an already-published solution while status='open': {title_claims_solved}")
    print(f"2. Non-resolving dummy DOI prefix (10.5555): {uses_dummy_doi}")
    print(f"3. Unimplemented pending verifier repo: {pending_verifier}")
    print(f"4. Statement specifies OQ. 339 or any equation/quantifier: {has_oq_spec}")

    n_samples = 20
    sampled_residuals = [abs(poly_mismatch(Fraction(k), n_samples)) for k in range(1, n_samples + 1)]
    max_sampled_error = max(sampled_residuals)
    untested_point = Fraction(n_samples + 1)
    untested_error = abs(poly_mismatch(untested_point, n_samples))

    assert title_claims_solved
    assert uses_dummy_doi
    assert pending_verifier
    assert not has_oq_spec
    assert max_sampled_error == Fraction(0)
    assert untested_error == Fraction(math.factorial(n_samples))

    print("\n=== Quantitative Proof: Tier-1 Formal vs Exact Numeric Bypass ===")
    print(f"Exact rational samples checked (x = 1 to {n_samples}): {n_samples}")
    print(f"Max residual on sampled points (zero approximation): {max_sampled_error}")
    print(f"True residual at untested point x = {untested_point}: {untested_error}")
    print(f"Error ratio (untested vs verified sample): {untested_error} / 0 (unbounded)")


if __name__ == "__main__":
    main()
