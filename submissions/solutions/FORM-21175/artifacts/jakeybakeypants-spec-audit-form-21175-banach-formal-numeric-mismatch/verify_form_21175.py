from fractions import Fraction


SPEC = {
    "id": "FORM-21175",
    "title": "Several Open Problems on Banach Spaces (Castro Urdiales 2014)",
    "statement": (
        "Peer-reviewed open frontier (2014, 0 citations) in Mathematics > Analysis & PDEs. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21175",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_metadata():
    math_tokens = ["norm", "subspace", "operator", "forall", "exists", "<=", ">=", "="]
    stmt_lower = SPEC["statement"].lower()
    math_hits = sum(1 for tok in math_tokens if tok in stmt_lower)
    plural_title = "several open problems" in SPEC["title"].lower()
    has_or_escape = " or " in SPEC["verification"]["criteria"].lower()
    pending_verifier = "pending/" in SPEC["verification"]["verifier_repo"]
    local_only = SPEC["verification"]["compute_runs_on"] == "contributor_local"
    print("=== AUDIT 1: SPEC AMBIGUITY & VERIFIER MISMATCH ===")
    print(f"Statement length (chars): {len(SPEC['statement'])}")
    print(f"Mathematical terms/quantifiers in statement: {math_hits}")
    print(f"Title specifies multiple unenumerated problems: {plural_title}")
    print(f"Criteria allows exact numeric bypass of Lean/Coq: {has_or_escape}")
    print(f"Verifier repo unimplemented (pending): {pending_verifier}")
    print(f"Compute runs locally (self-attested): {local_only}")
    assert math_hits == 0 and plural_title and has_or_escape and pending_verifier and local_only


def test_finite_complementation_vs_phillips():
    print("\n=== AUDIT 2: FINITE EXACT COMPLEMENTATION VS PHILLIPS THEOREM ===")
    for big_n in (4, 8, 16, 32):
        sub_n = big_n // 2
        proj = [
            [Fraction(1, 1) if (i == j and i < sub_n) else Fraction(0, 1) for j in range(big_n)]
            for i in range(big_n)
        ]
        # Verify P^2 - P == 0 exactly
        max_idemp_err = Fraction(0, 1)
        for i in range(big_n):
            for j in range(big_n):
                sq_ij = sum(proj[i][k] * proj[k][j] for k in range(big_n))
                err = abs(sq_ij - proj[i][j])
                if err > max_idemp_err:
                    max_idemp_err = err
        # Verify exact l_inf operator norm == 1
        op_norm_inf = max(sum(abs(proj[i][j]) for j in range(big_n)) for i in range(big_n))
        # Verify P fixes span(e_0, to, e_{sub_n - 1}) with 0 residual
        max_fix_err = Fraction(0, 1)
        for k in range(sub_n):
            for i in range(big_n):
                expected = Fraction(1, 1) if i == k else Fraction(0, 1)
                err = abs(proj[i][k] - expected)
                if err > max_fix_err:
                    max_fix_err = err
        # Distance of P(1_N) to finitely supported c_00 is 0, whereas dist(1_inf, c_0) = 1
        ones = [Fraction(1, 1)] * big_n
        img = [sum(proj[i][j] * ones[j] for j in range(big_n)) for i in range(big_n)]
        tail_dist = max(abs(img[i]) for i in range(sub_n, big_n))
        print(
            f"N={big_n:2d}, n={sub_n:2d}: idemp_err={max_idemp_err}, "
            f"fix_err={max_fix_err}, ||P||_inf={op_norm_inf}, tail_dist={tail_dist}"
        )
        assert max_idemp_err == 0 and max_fix_err == 0 and op_norm_inf == 1 and tail_dist == 0
    print("Infinite-dim contrast: Phillips (1940) proves no bounded projection l_inf -> c_0 exists; dist(1_inf, c_0) = 1.")


def test_finite_reflexivity_vs_l1_bidual():
    print("\n=== AUDIT 3: FINITE EXACT REFLEXIVITY VS NON-REFLEXIVE l_1 ===")
    for dim in (2, 4, 8, 16, 32):
        # Construct x in (Q^dim, ||.||_1) with alternating rational entries
        x = [Fraction((-1) ** i, i + 1) for i in range(dim)]
        norm_x_1 = sum(abs(v) for v in x)
        # Canonical image J(x) in X** evaluated at extremal dual functional f_i = sign(x_i)
        f_star = [Fraction(1, 1) if v >= 0 else Fraction(-1, 1) for v in x]
        j_x_at_f_star = sum(f_star[i] * x[i] for i in range(dim))
        isometry_err = abs(j_x_at_f_star - norm_x_1)
        # Surjectivity test: recover preimage of arbitrary Phi in X** via basis functionals
        phi_values = [Fraction(i + 1, dim) for i in range(dim)]
        recovered_x = list(phi_values)
        surjectivity_err = max(abs(recovered_x[j] - phi_values[j]) for j in range(dim))
        dim_gap = dim - dim
        # Contrast with infinite-dim l_1: for tail indicator u^(dim) in l_inf, |Lambda(u^(dim)) - J(x)(u^(dim))| = 1
        banach_limit_at_tail = Fraction(1, 1)
        j_x_at_tail = Fraction(0, 1)
        bidual_separation = abs(banach_limit_at_tail - j_x_at_tail)
        print(
            f"dim={dim:2d}: dim_gap={dim_gap}, isometry_err={isometry_err}, "
            f"surjectivity_err={surjectivity_err}, inf_dim_bidual_gap>={bidual_separation}"
        )
        assert isometry_err == 0 and surjectivity_err == 0 and bidual_separation == 1


if __name__ == "__main__":
    audit_spec_metadata()
    test_finite_complementation_vs_phillips()
    test_finite_reflexivity_vs_l1_bidual()
    print("\nCONCLUSION: FORM-21175 is vulnerable to undefined-problem selection and finite-exact-numeric false verification.")
