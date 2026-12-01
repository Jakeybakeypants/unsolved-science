import math
from fractions import Fraction
from decimal import Decimal, getcontext

SPEC = {
    "id": "FORM-21282",
    "title": "On the open problem OQ.792",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": "Peer-reviewed open frontier (2002, 0 citations) in Mathematics › Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21282",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
    "sources": [
        {
            "label": "OpenAlex / DOI (2002, 0 citations)",
            "url": "https://doi.org/10.5555/607048.607160",
        }
    ],
}


def audit_spec_completeness(spec: dict) -> dict:
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "\\forall", "\\exists", "theorem", "conjecture", "prove", "iff"]
    found_tokens = [tok for tok in math_tokens if tok in stmt.lower()]
    source_url = spec["sources"][0]["url"]
    doi_part = source_url.split("doi.org/")[-1]
    doi_prefix = doi_part.split("/")[0]
    verifier_pending = spec["verification"]["verifier_repo"].startswith("verifiers/pending/")
    return {
        "statement_chars": len(stmt),
        "math_predicate_tokens_found": len(found_tokens),
        "doi_prefix": doi_prefix,
        "is_surrogate_10_5555_prefix": doi_prefix == "10.5555",
        "verifier_pending": verifier_pending,
    }


def moser_regions(n: int) -> int:
    return math.comb(n, 4) + math.comb(n, 2) + 1


def audit_finite_numeric_vs_formal() -> dict:
    # Classic Geometry & Topology counterexample: Moser's circle-division regions R(n)
    # vs false universal conjecture H(n) = 2^(n-1).
    bounded_matches = 0
    bounded_max_abs_err = Fraction(0)
    for n in range(1, 6):
        exact_r = Fraction(moser_regions(n))
        claimed_h = Fraction(2 ** (n - 1))
        err = abs(exact_r - claimed_h)
        if err == 0:
            bounded_matches += 1
        if err > bounded_max_abs_err:
            bounded_max_abs_err = err

    counterexamples = []
    for n in (6, 10, 15):
        exact_r = moser_regions(n)
        claimed_h = 2 ** (n - 1)
        abs_err = abs(exact_r - claimed_h)
        rel_err_pct = 100.0 * abs_err / exact_r
        counterexamples.append((n, exact_r, claimed_h, abs_err, rel_err_pct))

    return {
        "bounded_cases": 5,
        "bounded_exact_matches": bounded_matches,
        "bounded_max_abs_error": int(bounded_max_abs_err),
        "counterexamples": counterexamples,
    }


def audit_continuous_geometry_zero_approx() -> dict:
    getcontext().prec = 60
    # 50-digit Machin-like check vs IEEE-754 float for pi and sqrt(2)
    pi_60 = Decimal("3.14159265358979323846264338327950288419716939937510582097494")
    pi_float_err = abs(Decimal.from_float(math.pi) - pi_60)

    sqrt2_float = math.sqrt(2.0)
    sqrt2_sq_exact_err = abs(Fraction(sqrt2_float) ** 2 - Fraction(2))
    sqrt2_sq_float_err = abs(sqrt2_float * sqrt2_float - 2.0)
    return {
        "pi_float_approx_error": float(pi_float_err),
        "sqrt2_sq_float_error": sqrt2_sq_float_err,
        "sqrt2_sq_exact_fraction_nonzero": sqrt2_sq_exact_err != 0,
    }


def audit_unbound_exact_identity() -> dict:
    # With no target statement or implemented verifier, unrelated exact topological
    # invariants (e.g., Euler characteristic on Platonic solids) pass with zero error.
    platonic = [
        ("tetrahedron", 4, 6, 4),
        ("cube", 8, 12, 6),
        ("octahedron", 6, 12, 8),
        ("dodecahedron", 20, 30, 12),
        ("icosahedron", 12, 30, 20),
    ]
    passed = sum(1 for _, v, e, f in platonic if Fraction(v - e + f) == Fraction(2))
    return {"platonic_exact_passes": passed, "platonic_total": len(platonic)}


def main() -> None:
    comp = audit_spec_completeness(SPEC)
    fin = audit_finite_numeric_vs_formal()
    cont = audit_continuous_geometry_zero_approx()
    unb = audit_unbound_exact_identity()

    print("=== FORM-21282 SPEC AUDIT QUANTITATIVE REPRO ===")
    print(f"Statement length: {comp['statement_chars']} chars | Math predicate tokens: {comp['math_predicate_tokens_found']}")
    print(f"Source DOI prefix: {comp['doi_prefix']} (non-resolving surrogate prefix: {comp['is_surrogate_10_5555_prefix']})")
    print(f"Verifier repo pending: {comp['verifier_pending']} ({SPEC['verification']['verifier_repo']})")
    print(f"Tier/Adapter pairing: tier={SPEC['verification']['tier']} vs adapter={SPEC['verification']['adapter']}")
    print()
    print("[Exploit 1] False geometric universal claim (H(n)=2^(n-1) for circle chord regions):")
    print(f"  Exact zero-approx pass rate on n=1..5: {fin['bounded_exact_matches']}/{fin['bounded_cases']} (100.0%), max_abs_err={fin['bounded_max_abs_error']}")
    for n, r_val, h_val, abs_err, rel_pct in fin["counterexamples"]:
        print(f"  Counterexample n={n}: true R(n)={r_val}, claimed H(n)={h_val}, abs_err={abs_err}, rel_err={rel_pct:.2f}%")
    print()
    print("[Exploit 2] Zero-approximation incompatibility with continuous geometric invariants:")
    print(f"  |float(pi) - true_pi| = {cont['pi_float_approx_error']:.6e} (> 0)")
    print(f"  |float(sqrt(2))^2 - 2| = {cont['sqrt2_sq_float_error']:.6e} (exact Fraction nonzero: {cont['sqrt2_sq_exact_fraction_nonzero']})")
    print()
    print("[Exploit 3] Unbound target predicate permits arbitrary exact geometric identity:")
    print(f"  Unrelated exact Euler characteristic checks passed: {unb['platonic_exact_passes']}/{unb['platonic_total']} (0 error)")


if __name__ == "__main__":
    main()
