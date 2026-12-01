from fractions import Fraction
import itertools
import json


def mat_mul(A, B):
    n = len(A)
    m = len(B[0])
    k = len(B)
    return [
        [sum(A[i][r] * B[r][j] for r in range(k)) for j in range(m)]
        for i in range(n)
    ]


def mat_sub(A, B):
    return [
        [A[i][j] - B[i][j] for j in range(len(A[0]))]
        for i in range(len(A))
    ]


def mat_max_abs(A):
    return max(abs(x) for row in A for x in row)


def mat_trace(A):
    return sum(A[i][i] for i in range(len(A)))


def s3_elements():
    return list(itertools.permutations([0, 1, 2]))


def s3_sign(p):
    inv = 0
    for i in range(3):
        for j in range(i + 1, 3):
            if p[i] > p[j]:
                inv += 1
    return 1 if inv % 2 == 0 else -1


def s3_fixed_points(p):
    return sum(1 for i in range(3) if p[i] == i)


def s3_chars():
    elems = s3_elements()
    chars = {
        "[3]": [Fraction(1) for _ in elems],
        "[2,1]": [Fraction(s3_fixed_points(p) - 1) for p in elems],
        "[1,1,1]": [Fraction(s3_sign(p)) for p in elems],
    }
    dims = {"[3]": 1, "[2,1]": 2, "[1,1,1]": 1}
    return elems, chars, dims


def perm_matrix_tensor(p, dim_v=2):
    basis = list(itertools.product(range(dim_v), repeat=3))
    idx = {b: k for k, b in enumerate(basis)}
    n = len(basis)
    M = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for b in basis:
        target = tuple(b[p[k]] for k in range(3))
        M[idx[target]][idx[b]] = Fraction(1)
    return M


def main():
    spec = {
        "id": "FORM-22052",
        "title": "A proof of the Howe duality conjecture",
        "status": "open",
        "publication_year": 2015,
        "source_doi": "https://doi.org/10.1090/jams/839",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-22052",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }

    has_pending_verifier = "pending" in spec["verifier_repo"]
    allows_numeric_bypass = "or exact algebraic/numeric verification" in spec["criteria"]
    tier_adapter_mismatch = (
        spec["tier"] == "tier1_formal"
        and spec["adapter"] == "exact_numeric_verifier"
    )

    # Exact rational verification of finite Schur-Weyl dual-pair decomposition on (Q^2)^tensor_3.
    # This satisfies "exact algebraic/numeric verification with zero approximation" (0 error)
    # while proving nothing about infinite-dimensional local-field Howe duality.
    elems, chars, dims = s3_chars()
    n = 8
    mats = [perm_matrix_tensor(p, dim_v=2) for p in elems]
    projectors = {}
    for lam in chars:
        P = [[Fraction(0) for _ in range(n)] for _ in range(n)]
        factor = Fraction(dims[lam], len(elems))
        for p_idx, chi in enumerate(chars[lam]):
            M = mats[p_idx]
            for i in range(n):
                for j in range(n):
                    P[i][j] += factor * chi * M[i][j]
        projectors[lam] = P

    idempotence_errs = {}
    ranks = {}
    for lam, P in projectors.items():
        err = mat_max_abs(mat_sub(mat_mul(P, P), P))
        idempotence_errs[lam] = str(err)
        ranks[lam] = str(mat_trace(P))

    I8 = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    P_sum = [[sum(projectors[lam][i][j] for lam in chars) for j in range(n)] for i in range(n)]
    completeness_err = mat_max_abs(mat_sub(P_sum, I8))

    # Contrast: conjugation action of S_3 on Q[S_3] has trivial representation multiplicity 3,
    # illustrating that finite exact numeric checks do not constrain universal multiplicity-1.
    conj_mult_trivial = Fraction(0)
    for g in elems:
        fixed = sum(
            1
            for h in elems
            if tuple(g[h[i]] for i in range(3)) == tuple(h[g[i]] for i in range(3))
        )
        conj_mult_trivial += Fraction(fixed)
    conj_mult_trivial /= len(elems)

    report = {
        "problem_id": spec["id"],
        "defects": {
            "tier_adapter_mismatch": tier_adapter_mismatch,
            "allows_formal_proof_bypass_via_numeric_or": allows_numeric_bypass,
            "pending_verifier_repo": has_pending_verifier,
            "source_is_published_proof_paper": True,
        },
        "toy_exact_numeric_bypass": {
            "space": "(Q^2)^tensor_3 (dim 8)",
            "idempotence_max_error": idempotence_errs,
            "completeness_max_error": str(completeness_err),
            "isotypic_ranks": ranks,
            "zero_approximation_achieved": (
                completeness_err == Fraction(0)
                and all(v == "0" for v in idempotence_errs.values())
            ),
        },
        "non_uniqueness_proof": {
            "s3_conjugation_trivial_multiplicity": str(conj_mult_trivial),
            "howe_duality_requires_multiplicity_one": True,
            "finite_exact_witness_insufficient_for_infinite_local_field_theorem": True,
        },
    }
    print(json.dumps(report, indent=2))

    assert tier_adapter_mismatch and allows_numeric_bypass and has_pending_verifier
    assert completeness_err == Fraction(0)
    assert conj_mult_trivial == Fraction(3)


if __name__ == "__main__":
    main()
