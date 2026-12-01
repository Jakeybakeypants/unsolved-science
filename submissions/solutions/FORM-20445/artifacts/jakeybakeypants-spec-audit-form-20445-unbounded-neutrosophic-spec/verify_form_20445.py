from fractions import Fraction
import json


def mul_q_i(x, y, c, d):
    """Exact multiplication in Q[I]/(I^2 - c*I - d)."""
    a1, b1 = x
    a2, b2 = y
    real_part = a1 * a2 + b1 * b2 * d
    ind_part = a1 * b2 + a2 * b1 + b1 * b2 * c
    return (real_part, ind_part)


def sub_q_i(x, y):
    return (x[0] - y[0], x[1] - y[1])


def det_2x2_q_i(mat, c, d):
    return sub_q_i(
        mul_q_i(mat[0][0], mat[1][1], c, d),
        mul_q_i(mat[0][1], mat[1][0], c, d),
    )


def is_unit_q_i(x, c, d):
    """Check invertibility of a + b*I in Q[I]/(I^2 - c*I - d)."""
    a, b = x
    # Matrix of left-multiplication by (a + b*I) in basis {1, I}:
    # [ a,    b*d   ]
    # [ b,    a+b*c ]
    norm_det = a * (a + b * c) - b * b * d
    return norm_det != 0, norm_det


def svnm_compose(A, B, mode):
    """Exact rational composition of n x n Single-Valued Neutrosophic Matrices."""
    n = len(A)
    out = [[None for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if mode == "max_min":
                t = max(min(A[i][k][0], B[k][j][0]) for k in range(n))
                ind = min(max(A[i][k][1], B[k][j][1]) for k in range(n))
                f = min(max(A[i][k][2], B[k][j][2]) for k in range(n))
            elif mode == "max_product":
                t = max(A[i][k][0] * B[k][j][0] for k in range(n))
                ind = min(A[i][k][1] + B[k][j][1] - A[i][k][1] * B[k][j][1] for k in range(n))
                f = min(A[i][k][2] + B[k][j][2] - A[i][k][2] * B[k][j][2] for k in range(n))
            else:
                raise ValueError("unknown mode")
            out[i][j] = (t, ind, f)
    return out


def svnm_l1_diff(A, B):
    n = len(A)
    total = Fraction(0, 1)
    for i in range(n):
        for j in range(n):
            for p in range(3):
                total += abs(A[i][j][p] - B[i][j][p])
    return total


def bool_max_min_mul(A, B):
    n = len(A)
    return [
        [max(min(A[i][k], B[k][j]) for k in range(n)) for j in range(n)]
        for i in range(n)
    ]


def stabilization_step(A, max_steps=12):
    cur = [row[:] for row in A]
    for k in range(1, max_steps + 1):
        nxt = bool_max_min_mul(cur, A)
        if nxt == cur:
            return k
        cur = nxt
    return None


def main():
    # 1. Spec structural audit checks for FORM-20445
    spec = {
        "id": "FORM-20445",
        "title": "A Review On Recent Developments of Neutrosophic Matrix Theory and Open Problems",
        "subfield": "Number Theory",
        "statement_len": 149,
        "verification_tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20445",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    }

    # 2. Algebraic indeterminacy ambiguity under exact rational arithmetic
    # Matrix A = [[1, I], [I, 1]] over Q[I]
    one = (Fraction(1, 1), Fraction(0, 1))
    ind = (Fraction(0, 1), Fraction(1, 1))
    A_ring = [[one, ind], [ind, one]]

    ring_variants = {
        "idempotent (I^2 = I)": (1, 0),
        "nilpotent (I^2 = 0)": (0, 0),
        "involutory (I^2 = 1)": (0, 1),
    }
    ring_results = {}
    for name, (c, d) in ring_variants.items():
        det_val = det_2x2_q_i(A_ring, c, d)
        invertible, norm_det = is_unit_q_i(det_val, c, d)
        ring_results[name] = {
            "det_a": str(det_val[0]),
            "det_b_I": str(det_val[1]),
            "norm_det": str(norm_det),
            "invertible": invertible,
        }

    # 3. Single-Valued Neutrosophic Matrix (SVNM) composition ambiguity
    half = Fraction(1, 2)
    M = [[(half, half, half), (half, half, half)], [(half, half, half), (half, half, half)]]
    M2_mm = svnm_compose(M, M, "max_min")
    M2_mp = svnm_compose(M, M, "max_product")
    err_mm = svnm_l1_diff(M2_mm, M)
    err_mp = svnm_l1_diff(M2_mp, M)
    cross_err = svnm_l1_diff(M2_mm, M2_mp)

    # 4. Disjunctive tier1_formal vs finite exact_numeric_verifier overfitting
    # Claim: max-min power sequence A^k stabilizes at step k <= n
    n2_cases = [
        [[1, 0], [0, 1]],
        [[1, 1], [0, 1]],
        [[1, 0], [1, 1]],
        [[0, 0], [1, 0]],
    ]
    n2_pass = sum(1 for mat in n2_cases if (stabilization_step(mat) or 99) <= 2)

    # Counterexample at n = 3 (Wielandt digraph matrix): stabilizes at k = 5 > n = 3
    wielandt_n3 = [
        [0, 1, 0],
        [0, 0, 1],
        [1, 1, 0],
    ]
    wielandt_k = stabilization_step(wielandt_n3)

    report = {
        "problem_id": spec["id"],
        "spec_defects": {
            "missing_concrete_conjecture": True,
            "pending_verifier_repo": spec["verifier_repo"],
            "subfield_misclassification": f"{spec['subfield']} != Neutrosophic Linear Algebra",
            "disjunctive_tier1_bypass": "Formal proof OR exact_numeric_verifier on contributor_local",
        },
        "ring_determinant_contradiction_exact_Q": ring_results,
        "svnm_idempotence_contradiction_exact_Q": {
            "max_min_L1_error": str(err_mm),
            "max_product_L1_error": str(err_mp),
            "cross_composition_L1_discrepancy": str(cross_err),
        },
        "finite_numeric_overfitting_demo": {
            "n2_sample_pass_rate": f"{n2_pass}/{len(n2_cases)} (100.0%)",
            "n3_wielandt_stabilization_step": wielandt_k,
            "bound_k_le_n_violated": wielandt_k > 3,
        },
    }
    print(json.dumps(report, indent=2))
    assert ring_results["idempotent (I^2 = I)"]["invertible"] is False
    assert ring_results["nilpotent (I^2 = 0)"]["invertible"] is True
    assert err_mm == 0 and err_mp == 3 and cross_err == 3
    assert n2_pass == len(n2_cases) and wielandt_k == 5


if __name__ == "__main__":
    main()
