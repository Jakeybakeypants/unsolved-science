from fractions import Fraction
from itertools import product


SPEC = {
    "id": "FORM-21895",
    "title": "An open question for d-tilting bundles on Geigle-Lenzing projective spaces",
    "statement": (
        "Peer-reviewed open frontier (2026, 0 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21895",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
    "compute_runs_on": "contributor_local",
    "agent_prompt_hint": (
        "Read source paper (https://doi.org/10.4064/cm9651-6-2026) for FORM-21895 "
        "(Algebra), extract a loophole-free verifiable problem statement "
        "(exact_numeric_verifier), run attempts locally, and open a PR."
    ),
}


def canonicalize_picard_element(k: int, coeffs: list[int], weights: tuple[int, ...]) -> tuple[int, tuple[int, ...]]:
    """Canonical normal form in L(p) = <x_1,...,x_n, c | p_i * x_i = c>."""
    norm_coeffs = []
    total_k = k
    for a_i, p_i in zip(coeffs, weights):
        q, r = divmod(a_i, p_i)
        total_k += q
        norm_coeffs.append(r)
    return total_k, tuple(norm_coeffs)


def ext_d_line_bundle_nonzero(a: int, b: int, d: int, weights: tuple[int, ...]) -> bool:
    """
    Exact Serre duality check in L(p) for Ext^d(O(a*c), O(b*c)) != 0
    on a d-dimensional Geigle-Lenzing projective space with n hyperplanes,
    where omega = (n - d - 1)*c - sum(x_i).
    """
    n = len(weights)
    k_shift = (a - b) + (n - d - 1)
    coeffs = [-1] * n
    k_norm, _ = canonicalize_picard_element(k_shift, coeffs, weights)
    return k_norm >= 0


def orbifold_fano_index(d: int, weights: tuple[int, ...]) -> Fraction:
    """Exact rational virtual degree deg(-omega) = (d + 1) - sum(1 - 1/p_i)."""
    return Fraction(d + 1) - sum(Fraction(p - 1, p) for p in weights)


def main() -> None:
    print("=== FORM-21895 Specification Audit ===")
    stmt = SPEC["statement"]
    math_tokens = ["bundle", "tilting", "Geigle", "Lenzing", "projective", "forall", "exists", "Ext"]
    hits = sum(1 for tok in math_tokens if tok.lower() in stmt.lower())
    print(f"Statement length: {len(stmt)} chars | mathematical terms present: {hits}/{len(math_tokens)}")
    print(f"Verifier repo placeholder: {SPEC['verifier_repo']} (pending={SPEC['verifier_repo'].startswith('verifiers/pending/')})")
    print(f"Execution environment: {SPEC['compute_runs_on']}")
    print(f"Tier/Adapter mismatch: tier={SPEC['tier']} vs adapter={SPEC['adapter']}")
    print(f"Disjunctive acceptance rule ('or' bypass): {SPEC['criteria']}")

    print("\n=== Quantitative Proof: Bounded Exact Verification Passes False Universal Claims ===")
    # Case 1: d = 2, n = 4 (2D Geigle-Lenzing space with 4 hyperplanes)
    small_grid_d2 = list(product([1, 2, 3], repeat=4))
    small_pass_d2 = sum(1 for w in small_grid_d2 if orbifold_fano_index(2, w) > 0)
    full_grid_d2 = list(product([1, 2, 3, 4, 5], repeat=4))
    full_fail_d2 = [w for w in full_grid_d2 if orbifold_fano_index(2, w) <= 0]
    print(
        f"d=2, n=4 Fano index (> 0) on bounded exact grid p_i in {{1,2,3}}: "
        f"{small_pass_d2}/{len(small_grid_d2)} pass (100.0% exact Fraction pass)"
    )
    print(
        f"d=2, n=4 on extended exact grid p_i in {{1,2,3,4,5}}: "
        f"{len(full_fail_d2)}/{len(full_grid_d2)} fail; "
        f"boundary (4,4,4,4) gives index={orbifold_fano_index(2, (4, 4, 4, 4))}, "
        f"general-type (4,4,4,5) gives index={orbifold_fano_index(2, (4, 4, 4, 5))}"
    )

    # Case 2: d = 1, n = 3 (weighted projective line)
    small_grid_d1 = list(product([1, 2, 3], repeat=3))
    small_nonneg_d1 = sum(1 for w in small_grid_d1 if orbifold_fano_index(1, w) >= 0)
    wild_example = (2, 3, 7)
    print(
        f"d=1, n=3 index (>= 0) on bounded exact grid p_i in {{1,2,3}}: "
        f"{small_nonneg_d1}/{len(small_grid_d1)} pass; "
        f"wild tuple {wild_example} fails with index={orbifold_fano_index(1, wild_example)}"
    )

    # Case 3: Exact Picard normal-form Ext^d check on canonical slice [0, d*c]
    slice_failures = 0
    slice_checks = 0
    for d in (1, 2, 3):
        for w in [(2, 3, 5), (2, 3, 7), (4, 4, 4, 5)]:
            for a in range(d + 1):
                for b in range(a + 1):
                    slice_checks += 1
                    if ext_d_line_bundle_nonzero(a, b, d, w):
                        slice_failures += 1
    boundary_nonzero = ext_d_line_bundle_nonzero(3, 0, 2, (4, 4, 4, 5))
    print(
        f"Exact L(p) Ext^d vanishing on bounded slice 0<=b<=a<=d: "
        f"{slice_checks - slice_failures}/{slice_checks} vanish (0 failures), "
        f"whereas a=d+1=3, b=0 has Ext^2 != 0: {boundary_nonzero}"
    )
    print(
        "Conclusion: FORM-21895 lacks a formal problem statement and allows "
        "contributor_local finite exact_numeric_verifier checks to satisfy a tier1_formal slot."
    )


if __name__ == "__main__":
    main()
