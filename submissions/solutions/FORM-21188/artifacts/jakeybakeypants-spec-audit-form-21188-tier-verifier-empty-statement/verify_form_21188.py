from fractions import Fraction


def exact_det(matrix):
    n = len(matrix)
    mat = [[Fraction(val) for val in row] for row in matrix]
    det = Fraction(1)
    for col in range(n):
        pivot = None
        for row in range(col, n):
            if mat[row][col] != 0:
                pivot = row
                break
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            mat[col], mat[pivot] = mat[pivot], mat[col]
            det = -det
        piv_val = mat[col][col]
        det *= piv_val
        for row in range(col + 1, n):
            factor = mat[row][col] / piv_val
            if factor != 0:
                for k in range(col, n):
                    mat[row][k] -= factor * mat[col][k]
    return det


def hankel_matrix(moments, order):
    return [[Fraction(moments[i + j]) for j in range(order)] for i in range(order)]


def main():
    spec = {
        "id": "FORM-21188",
        "title": "On Curto's open problem",
        "statement": "Peer-reviewed open frontier (2013, 0 citations) in Mathematics > Algebra. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21188",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
        "compute_runs_on": "contributor_local",
    }

    boilerplate_markers = [
        "Peer-reviewed open frontier",
        "Ready for anti-loophole formalization",
    ]
    has_boilerplate_only = all(m in spec["statement"] for m in boilerplate_markers)
    has_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    has_tier_adapter_mismatch = (
        spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier"
    )
    has_disjunctive_criteria = "or exact algebraic/numeric verification" in spec["criteria"]

    # Quantitative demonstration of the finite exact-numeric verification gap:
    # A rational moment sequence s = [1, 0, 1, 0, 2, 0, 3] passes 100% of exact
    # rational positivity checks (zero floating-point error) for orders k = 1, 2, 3,
    # yet violates positive definiteness at order k = 4 (det_4 = -1 < 0).
    moments = [1, 0, 1, 0, 2, 0, 3]
    minors = []
    for order in range(1, 5):
        h = hankel_matrix(moments, order)
        minors.append((order, exact_det(h)))

    bounded_pass_count = sum(1 for order, d in minors if order <= 3 and d > 0)
    bounded_pass_rate = bounded_pass_count / 3.0
    full_pass = all(d > 0 for _, d in minors)

    print("=== FORM-21188 Spec Audit Quantitative Repro ===")
    print(f"boilerplate_only_statement: {has_boilerplate_only}")
    print(f"pending_verifier_repo: {has_pending_verifier} ({spec['verifier_repo']})")
    print(f"tier_adapter_mismatch: {has_tier_adapter_mismatch} ({spec['tier']} vs {spec['adapter']})")
    print(f"disjunctive_numeric_loophole: {has_disjunctive_criteria}")
    print("leading_principal_minors_exact:")
    for order, d in minors:
        print(f"  order={order}: det={d}")
    print(f"bounded_exact_numeric_pass_rate (order<=3): {bounded_pass_rate:.4f} ({bounded_pass_count}/3)")
    print(f"universal_positivity_holds (order<=4): {full_pass}")

    assert has_boilerplate_only
    assert has_pending_verifier
    assert has_tier_adapter_mismatch
    assert has_disjunctive_criteria
    assert bounded_pass_rate == 1.0
    assert not full_pass


if __name__ == "__main__":
    main()
