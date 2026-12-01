import math
from fractions import Fraction

SPEC = {
    "id": "FORM-21317",
    "title": "On the open problem OQ. 632",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "status": "open",
    "publication_year": 2001,
    "cited_by_count": 0,
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21317",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def find_pell_solution(d_val: int) -> tuple[int, int, int]:
    a0 = math.isqrt(d_val)
    m, d, a = 0, 1, a0
    p_prev, p_curr = 1, a0
    q_prev, q_curr = 0, 1
    steps = 0
    while p_curr * p_curr - d_val * q_curr * q_curr != 1:
        m = d * a - m
        d = (d_val - m * m) // d
        a = (a0 + m) // d
        p_prev, p_curr = p_curr, a * p_curr + p_prev
        q_prev, q_curr = q_curr, a * q_curr + q_prev
        steps += 1
    return p_curr, q_curr, steps


def audit_spec() -> None:
    stmt = SPEC["statement"]
    ver = SPEC["verification"]

    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove", "find"]
    matched_tokens = [tok for tok in math_tokens if tok in stmt.lower()]
    is_pending_verifier = ver["verifier_repo"].startswith("verifiers/pending/")
    allows_numeric_or_formal = " or exact algebraic/numeric " in ver["criteria"].lower()
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal" and ver["adapter"] == "exact_numeric_verifier"
    )

    print("=== FORM-21317 Spec Audit Report ===")
    print(f"Title: {SPEC['title']}")
    print(f"Statement length (chars): {len(stmt)}")
    print(f"Mathematical predicate/quantifier tokens found in statement: {len(matched_tokens)}")
    print(f"Pending verifier repo: {is_pending_verifier} ({ver['verifier_repo']})")
    print(f"Contributor-local verification: {ver['compute_runs_on'] == 'contributor_local'}")
    print(f"Tier/Adapter mismatch (tier1_formal vs exact_numeric_verifier): {tier_adapter_mismatch}")
    print(f"Disjunctive criteria substitutes numeric check for formal proof: {allows_numeric_or_formal}")

    d_val = 61
    bound = 100_000
    exact_passes = 0
    for n in range(1, bound + 1):
        candidate = d_val * n * n + 1
        root = math.isqrt(candidate)
        if root * root != candidate:
            exact_passes += 1

    x_witness, y_witness, cf_steps = find_pell_solution(d_val)
    assert x_witness * x_witness - d_val * y_witness * y_witness == 1
    assert y_witness > bound

    print("\n--- Exploit 1: Bounded Exact Verification vs Universal Formal Proof ---")
    print(f"Tested exact integer predicate: 61*n^2 + 1 is not a square for 1 <= n <= {bound}")
    print(f"Exact passes (zero approximation): {exact_passes}/{bound} ({100.0 * exact_passes / bound:.2f}%)")
    print(f"Refuted at exact counterexample (found in {cf_steps} CF steps):")
    print(f"  n = {y_witness}, m = {x_witness}, 61*n^2 + 1 - m^2 = {d_val * y_witness**2 + 1 - x_witness**2}")

    platonic_solids = [
        ("tetrahedron", 4, 6, 4),
        ("cube", 8, 12, 6),
        ("octahedron", 6, 12, 8),
        ("dodecahedron", 20, 30, 12),
        ("icosahedron", 12, 30, 20),
    ]
    exact_residuals = [Fraction(v - e + f, 1) - Fraction(2, 1) for _, v, e, f in platonic_solids]
    zero_error_count = sum(1 for r in exact_residuals if r == Fraction(0, 1))

    print("\n--- Exploit 2: Unconstrained Statement Trivial-Target Substitution ---")
    print(f"Unrelated Geometry & Topology exact Fraction checks passed: {zero_error_count}/{len(platonic_solids)}")
    print(f"Max exact residual error: {max(abs(r) for r in exact_residuals)}")

    assert len(matched_tokens) == 0
    assert is_pending_verifier
    assert tier_adapter_mismatch
    assert allows_numeric_or_formal
    assert exact_passes == bound
    assert zero_error_count == len(platonic_solids)
    print("\nAUDIT CONCLUSION: CONFIRMED GENUINE SPEC LOOPHOLES IN FORM-21317.")


if __name__ == "__main__":
    audit_spec()
