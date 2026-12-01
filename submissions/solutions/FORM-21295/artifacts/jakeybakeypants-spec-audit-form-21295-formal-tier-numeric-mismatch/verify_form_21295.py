from fractions import Fraction

SPEC = {
    "id": "FORM-21295",
    "title": "On the open problem OQ.804",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2002, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21295",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
        "verification with zero approximation, submitted via reproducible PR."
    ),
    "compute_runs_on": "contributor_local",
    "doi": "10.5555/607048.607163",
}


def audit_spec_identifiability() -> dict:
    doi_prefix = SPEC["doi"].split("/", 1)[0]
    is_placeholder_doi = doi_prefix == "10.5555"
    has_math_operators = any(ch in SPEC["statement"] for ch in "=<>+-*/^∀∃∈")
    is_verifier_pending = SPEC["verifier_repo"].startswith("verifiers/pending/")
    has_disjunctive_bypass = " or " in SPEC["criteria"].lower()
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal"
        and SPEC["adapter"] == "exact_numeric_verifier"
    )
    return {
        "placeholder_doi_prefix": doi_prefix,
        "is_placeholder_doi": is_placeholder_doi,
        "statement_has_math_predicate": has_math_operators,
        "is_verifier_pending": is_verifier_pending,
        "has_disjunctive_formal_bypass": has_disjunctive_bypass,
        "tier_adapter_mismatch": tier_adapter_mismatch,
    }


def demo_topological_genus_gap() -> dict:
    # Exact integer Euler characteristic across 200 genus-0 icosahedral meshes
    genus0_errors = []
    for k in range(1, 201):
        v = 10 * k * k + 2
        e = 30 * k * k
        f = 20 * k * k
        assert 2 * e == 3 * f
        chi = Fraction(v - e + f, 1)
        genus0_errors.append(abs(chi - Fraction(2, 1)))

    # Exact closed triangulations of genus g >= 1 surfaces (p=10 grid per torus)
    p = 10
    higher_genus_errors = []
    for g in range(1, 21):
        v = g * p * p - 3 * (g - 1)
        e = 3 * g * p * p - 3 * (g - 1)
        f = 2 * g * p * p - 2 * (g - 1)
        assert 2 * e == 3 * f
        chi = Fraction(v - e + f, 1)
        higher_genus_errors.append(abs(chi - Fraction(2, 1)))

    g0_pass = sum(1 for err in genus0_errors if err == 0)
    hg_pass = sum(1 for err in higher_genus_errors if err == 0)
    return {
        "genus0_checked": len(genus0_errors),
        "genus0_exact_passes": g0_pass,
        "genus0_max_error": str(max(genus0_errors)),
        "higher_genus_checked": len(higher_genus_errors),
        "higher_genus_exact_passes": hg_pass,
        "higher_genus_max_error": str(max(higher_genus_errors)),
    }


def demo_dimensional_packing_gap() -> dict:
    # In R^d, 2^d unit spheres at (+-1, ..., +-1) fit inside [-2, 2]^d.
    # The central tangent sphere stays inside [-2, 2]^d iff (sqrt(d)-1)+1 <= 2,
    # i.e. exact rational condition Fraction(d, 1) <= Fraction(4, 1).
    bounded_margins = [Fraction(4 - d, 1) for d in range(1, 5)]
    high_dim_margins = [Fraction(4 - d, 1) for d in range(5, 101)]
    bounded_pass = sum(1 for m in bounded_margins if m >= 0)
    high_dim_pass = sum(1 for m in high_dim_margins if m >= 0)
    return {
        "bounded_dims_1_to_4_passes": f"{bounded_pass}/{len(bounded_margins)}",
        "high_dims_5_to_100_passes": f"{high_dim_pass}/{len(high_dim_margins)}",
        "max_squared_excess_at_d100": str(Fraction(100 - 4, 1)),
    }


def demo_unconstrained_identity_exploit() -> dict:
    # With no mathematical predicate in statement and pending verifier,
    # any exact rational identity achieves zero approximation error.
    errors = []
    for m in range(2, 52):
        for n in range(1, m):
            a = Fraction(m * m - n * n, 1)
            b = Fraction(2 * m * n, 1)
            c = Fraction(m * m + n * n, 1)
            errors.append(abs(a * a + b * b - c * c))
    return {
        "arbitrary_exact_instances": len(errors),
        "exact_pass_count": sum(1 for err in errors if err == 0),
        "max_abs_error": str(max(errors)),
    }


def main() -> None:
    ident = audit_spec_identifiability()
    topo = demo_topological_genus_gap()
    geom = demo_dimensional_packing_gap()
    exploit = demo_unconstrained_identity_exploit()

    print("=== FORM-21295 Spec Audit Repro ===")
    print("1. Identifiability & Verifier Metadata:")
    for k, v in ident.items():
        print(f"   {k}: {v}")
    print("2. Unsoundness of exact_numeric_verifier for tier1_formal (Topology):")
    for k, v in topo.items():
        print(f"   {k}: {v}")
    print("3. Unsoundness of bounded exact arithmetic in R^d (Geometry):")
    for k, v in geom.items():
        print(f"   {k}: {v}")
    print("4. Arbitrary exact identity zero-error exploit under empty spec:")
    for k, v in exploit.items():
        print(f"   {k}: {v}")


if __name__ == "__main__":
    main()
