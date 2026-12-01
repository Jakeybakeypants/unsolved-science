def add_poly(a, b, sign=1):
    out = dict(a)
    for k, v in b.items():
        nv = out.get(k, 0) + sign * v
        if nv == 0:
            out.pop(k, None)
        else:
            out[k] = nv
    return out


def mul_right_s1(elem, q):
    out = {}
    for k, c in elem.items():
        if k == "pi":
            out = add_poly(out, {"pi_s1": c})
        elif k == "pi_s1":
            out = add_poly(out, {"pi_s1": c * (q - 1), "pi": c * q})
        elif k == "pi_s0":
            out = add_poly(out, {"pi_s0_s1": c})
    return out


def mul_left_s1(elem, q):
    out = {}
    for k, c in elem.items():
        if k == "pi":
            out = add_poly(out, {"pi_s0": c})
        elif k == "pi_s1":
            out = add_poly(out, {"pi_s0_s1": c})
        elif k == "pi_s0":
            out = add_poly(out, {"pi_s0": c * (q - 1), "pi": c * q})
    return out


def mul_right_pi(elem):
    out = {}
    for k, c in elem.items():
        if k == "pi":
            out = add_poly(out, {"pi2": c})
        elif k == "pi_s1":
            out = add_poly(out, {"pi2_s0": c})
        elif k == "pi_s0":
            out = add_poly(out, {"pi2_s1": c})
    return out


def mul_left_pi(elem):
    out = {}
    for k, c in elem.items():
        if k == "pi":
            out = add_poly(out, {"pi2": c})
        elif k == "pi_s1":
            out = add_poly(out, {"pi2_s1": c})
        elif k == "pi_s0":
            out = add_poly(out, {"pi2_s0": c})
    return out


def all_2x2_minors_zero(M, p):
    for r1 in range(4):
        for r2 in range(r1 + 1, 4):
            for c1 in range(4):
                for c2 in range(c1 + 1, 4):
                    if (M[r1][c1] * M[r2][c2] - M[r1][c2] * M[r2][c1]) % p != 0:
                        return False
    return True


def verify_spec_defects():
    spec = {
        "id": "FORM-22030",
        "title": "Local models of Shimura varieties and a conjecture of Kottwitz",
        "status": "open",
        "publication_year": 2012,
        "statement": (
            "Peer-reviewed open frontier (2012, 164 citations) in Mathematics "
            "> Algebra. Ready for anti-loophole formalization, benchmarking, or "
            "verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-22030",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    }
    has_disjunctive_or = " or " in spec["criteria"].lower()
    is_pending_verifier = "pending" in spec["verifier_repo"]
    assert has_disjunctive_or and is_pending_verifier
    print("=== 1. SPECIFICATION & VERIFIER AUDIT (FORM-22030) ===")
    print(f"Statement length (chars): {len(spec['statement'])} (no conjecture stated)")
    print(f"Tier vs Adapter mismatch: {spec['tier']} vs {spec['adapter']}")
    print(f"Verifier repo: {spec['verifier_repo']} (pending={is_pending_verifier})")
    print(f"Disjunctive criteria ('or'): {has_disjunctive_or}; compute={spec['compute_runs_on']}")


def verify_gu31_nonflatness_f3():
    p = 3
    sym2 = [
        ((x00, x01), (x01, x11))
        for x00 in range(p)
        for x01 in range(p)
        for x11 in range(p)
    ]
    traceless_a = [
        ((a00, a01), (a10, (-a00) % p))
        for a00 in range(p)
        for a01 in range(p)
        for a10 in range(p)
    ]

    total_checked = 0
    naive_points = 0
    flat_points = 0
    spurious_rank2_points = 0

    for A in traceless_a:
        AT = ((A[0][0], A[1][0]), (A[0][1], A[1][1]))
        A2 = (
            ((A[0][0] * A[0][0] + A[0][1] * A[1][0]) % p, (A[0][0] * A[0][1] + A[0][1] * A[1][1]) % p),
            ((A[1][0] * A[0][0] + A[1][1] * A[1][0]) % p, (A[1][0] * A[0][1] + A[1][1] * A[1][1]) % p),
        )
        AT2 = (
            ((AT[0][0] * AT[0][0] + AT[0][1] * AT[1][0]) % p, (AT[0][0] * AT[0][1] + AT[0][1] * AT[1][1]) % p),
            ((AT[1][0] * AT[0][0] + AT[1][1] * AT[1][0]) % p, (AT[1][0] * AT[0][1] + AT[1][1] * AT[1][1]) % p),
        )
        for B in sym2:
            ab_bat = (
                (
                    (A[0][0] * B[0][0] + A[0][1] * B[1][0] + B[0][0] * AT[0][0] + B[0][1] * AT[1][0]) % p,
                    (A[0][0] * B[0][1] + A[0][1] * B[1][1] + B[0][0] * AT[0][1] + B[0][1] * AT[1][1]) % p,
                ),
                (
                    (A[1][0] * B[0][0] + A[1][1] * B[1][0] + B[1][0] * AT[0][0] + B[1][1] * AT[1][0]) % p,
                    (A[1][0] * B[0][1] + A[1][1] * B[1][1] + B[1][0] * AT[0][1] + B[1][1] * AT[1][1]) % p,
                ),
            )
            if ab_bat != ((0, 0), (0, 0)):
                total_checked += len(sym2)
                continue
            for C in sym2:
                total_checked += 1
                if (
                    (A2[0][0] + B[0][0] * C[0][0] + B[0][1] * C[1][0]) % p != 0
                    or (A2[0][1] + B[0][0] * C[0][1] + B[0][1] * C[1][1]) % p != 0
                    or (A2[1][0] + B[1][0] * C[0][0] + B[1][1] * C[1][0]) % p != 0
                    or (A2[1][1] + B[1][0] * C[0][1] + B[1][1] * C[1][1]) % p != 0
                ):
                    continue
                if (
                    (C[0][0] * A[0][0] + C[0][1] * A[1][0] + AT[0][0] * C[0][0] + AT[0][1] * C[1][0]) % p != 0
                    or (C[0][0] * A[0][1] + C[0][1] * A[1][1] + AT[0][0] * C[0][1] + AT[0][1] * C[1][1]) % p != 0
                    or (C[1][0] * A[0][0] + C[1][1] * A[1][0] + AT[1][0] * C[0][0] + AT[1][1] * C[1][0]) % p != 0
                    or (C[1][0] * A[0][1] + C[1][1] * A[1][1] + AT[1][0] * C[0][1] + AT[1][1] * C[1][1]) % p != 0
                ):
                    continue
                if (
                    (C[0][0] * B[0][0] + C[0][1] * B[1][0] + AT2[0][0]) % p != 0
                    or (C[0][0] * B[0][1] + C[0][1] * B[1][1] + AT2[0][1]) % p != 0
                    or (C[1][0] * B[0][0] + C[1][1] * B[1][0] + AT2[1][0]) % p != 0
                    or (C[1][0] * B[0][1] + C[1][1] * B[1][1] + AT2[1][1]) % p != 0
                ):
                    continue

                naive_points += 1
                X = [
                    [A[0][0], A[0][1], B[0][0], B[0][1]],
                    [A[1][0], A[1][1], B[1][0], B[1][1]],
                    [C[0][0], C[0][1], AT[0][0], AT[0][1]],
                    [C[1][0], C[1][1], AT[1][0], AT[1][1]],
                ]
                if all_2x2_minors_zero(X, p):
                    flat_points += 1
                else:
                    spurious_rank2_points += 1

    expected_flat = 1 + (p - 1) * (p + 1) ** 2
    expected_spurious = 2 * (p ** 2) * (p ** 2 - 1)
    assert total_checked == 19683
    assert flat_points == expected_flat == 33
    assert spurious_rank2_points == expected_spurious == 144
    assert naive_points == 177

    print("\n=== 2. LOCAL MODEL NON-FLATNESS BLIND SPOT (GU(3,1) over F_3) ===")
    print(f"Exact chart matrices checked: {total_checked}")
    print(f"Flat M^loc(F_3) points (wedge^2(X)=0, dim 3): {flat_points}")
    print(f"Spurious rank-2 points in M^naive(F_3) (dim 4 > 3): {spurious_rank2_points}")
    print(f"Total M^naive(F_3) points: {naive_points} ({100.0 * spurious_rank2_points / naive_points:.2f}% non-liftable)")


def verify_hecke_centrality_blind_spot():
    prime_powers = [1, 2, 3, 4, 5, 7, 8, 9, 11, 13, 16]
    naive_passed_q1 = False
    naive_failed_q_gt_1 = 0

    for q in prime_powers:
        z_true = {"pi_s1": 1, "pi_s0": 1, "pi": -(q - 1)}
        z_naive = {"pi_s1": 1, "pi_s0": 1}

        assert z_true["pi_s1"] == z_naive["pi_s1"] and z_true["pi_s0"] == z_naive["pi_s0"]

        comm_true_s1 = add_poly(mul_right_s1(z_true, q), mul_left_s1(z_true, q), sign=-1)
        comm_true_pi = add_poly(mul_right_pi(z_true), mul_left_pi(z_true), sign=-1)
        assert comm_true_s1 == {} and comm_true_pi == {}

        comm_naive_s1 = add_poly(mul_right_s1(z_naive, q), mul_left_s1(z_naive, q), sign=-1)
        if q == 1:
            assert comm_naive_s1 == {}
            naive_passed_q1 = True
        else:
            assert comm_naive_s1 == {"pi_s1": q - 1, "pi_s0": -(q - 1)}
            naive_failed_q_gt_1 += 1

    print("\n=== 3. KOTTWITZ TRACE / HECKE CENTRALITY BLIND SPOT (GL_2) ===")
    print(f"Z_naive matches Z_true on smooth strata for all {len(prime_powers)} tested q: True")
    print(f"Z_naive passes full centrality at q=1 (Weyl group): {naive_passed_q1}")
    print(f"Z_naive fails centrality in H_q(GL_2) for q >= 2: {naive_failed_q_gt_1}/{len(prime_powers) - 1} cases")
    print("Exact defect at singular stratum pi: Z_true(pi) = 1 - q vs Z_naive(pi) = 0")


if __name__ == "__main__":
    verify_spec_defects()
    verify_gu31_nonflatness_f3()
    verify_hecke_centrality_blind_spot()
