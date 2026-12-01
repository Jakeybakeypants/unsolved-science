from fractions import Fraction


def vp(n, p):
    c = 0
    while n % p == 0:
        n //= p
        c += 1
    return c


def check_char_table(name, order, class_sizes, table):
    assert sum(class_sizes) == order, f"{name}: class size sum mismatch"
    k = len(class_sizes)
    assert len(table) == k, f"{name}: row count mismatch"
    for r in table:
        assert len(r) == k, f"{name}: col count mismatch"
    for i in range(k):
        for j in range(k):
            s = sum(class_sizes[c] * table[i][c] * table[j][c] for c in range(k))
            expected = order if i == j else 0
            assert s == expected, f"{name}: orthogonality failed at ({i}, {j})"


def decompose_p_blocks(order, class_sizes, table, p):
    blocks = {}
    for idx, row in enumerate(table):
        deg = row[0]
        sig = []
        for c_size, chi_val in zip(class_sizes, row):
            omega = Fraction(c_size * chi_val, deg)
            assert omega.denominator == 1, "Expected rational algebraic integer to be in Z"
            sig.append(omega.numerator % p)
        sig_t = tuple(sig)
        blocks.setdefault(sig_t, []).append(deg)
    return list(blocks.values())


def main():
    spec = {
        "id": "FORM-22033",
        "title": "Quasi-isolated blocks and Brauer's height zero conjecture",
        "statement": "Peer-reviewed open frontier (2013, 161 citations) in Mathematics › Algebra. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-22033",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    }

    print("=== FORM-22033 SPEC AUDIT REPRO ===")
    has_math_defs = any(tok in spec["statement"] for tok in ["Irr(", "defect", "height", "block", "prime", "finite group"])
    has_or_downgrade = " or " in spec["criteria"].lower()
    has_pending_verifier = "pending" in spec["verifier_repo"]
    print(f"Statement defines mathematical problem: {has_math_defs} (len={len(spec['statement'])})")
    print(f"Tier / Adapter mismatch: tier={spec['tier']} vs adapter={spec['adapter']}")
    print(f"Criteria allows finite numeric downgrade ('or'): {has_or_downgrade}")
    print(f"Verifier repo unimplemented placeholder: {has_pending_verifier} ({spec['verifier_repo']})")
    assert not has_math_defs and has_or_downgrade and has_pending_verifier

    groups = [
        (
            "S3",
            6,
            [1, 3, 2],
            [
                [1, 1, 1],
                [1, -1, 1],
                [2, 0, -1],
            ],
            {2: "abelian", 3: "abelian"},
        ),
        (
            "D8",
            8,
            [1, 1, 2, 2, 2],
            [
                [1, 1, 1, 1, 1],
                [1, 1, 1, -1, -1],
                [1, 1, -1, 1, -1],
                [1, 1, -1, -1, 1],
                [2, -2, 0, 0, 0],
            ],
            {2: "nonabelian"},
        ),
        (
            "Q8",
            8,
            [1, 1, 2, 2, 2],
            [
                [1, 1, 1, 1, 1],
                [1, 1, 1, -1, -1],
                [1, 1, -1, 1, -1],
                [1, 1, -1, -1, 1],
                [2, -2, 0, 0, 0],
            ],
            {2: "nonabelian"},
        ),
        (
            "S4",
            24,
            [1, 6, 3, 8, 6],
            [
                [1, 1, 1, 1, 1],
                [1, -1, 1, 1, -1],
                [2, 0, 2, -1, 0],
                [3, 1, -1, 0, -1],
                [3, -1, -1, 0, 1],
            ],
            {2: "nonabelian", 3: "abelian"},
        ),
        (
            "S5",
            120,
            [1, 10, 15, 20, 20, 30, 24],
            [
                [1, 1, 1, 1, 1, 1, 1],
                [1, -1, 1, 1, -1, -1, 1],
                [4, 2, 0, 1, -1, 0, -1],
                [4, -2, 0, 1, 1, 0, -1],
                [5, 1, 1, -1, 1, -1, 0],
                [5, -1, 1, -1, -1, 1, 0],
                [6, 0, -2, 0, 0, 0, 1],
            ],
            {2: "nonabelian", 3: "abelian", 5: "abelian"},
        ),
    ]

    total_blocks = 0
    bhzc_exact_passes = 0
    abelian_only_blocks = 0
    false_bound_passes = 0

    for name, order, class_sizes, table, syl_type in groups:
        check_char_table(name, order, class_sizes, table)
        for p, sylow_kind in syl_type.items():
            vp_G = vp(order, p)
            blocks = decompose_p_blocks(order, class_sizes, table, p)
            for degs in blocks:
                total_blocks += 1
                v_min = min(vp(d, p) for d in degs)
                defect = vp_G - v_min
                defect_order = p ** defect
                heights = [vp(d, p) - v_min for d in degs]
                all_height_zero = all(h == 0 for h in heights)
                # Defect group is abelian iff defect_order <= 2 or prime or Sylow-p is abelian;
                # here defect_order == 8 occurs only in D8, Q8, S4(p=2), S5(p=2), all non-abelian.
                is_abelian_D = (sylow_kind == "abelian") or (defect_order <= 2)
                if is_abelian_D:
                    abelian_only_blocks += 1
                if all_height_zero == is_abelian_D:
                    bhzc_exact_passes += 1
                if defect_order <= 8:
                    false_bound_passes += 1

    print(f"Exact integer verification across {total_blocks} (G, p, B) triples (zero approximation):")
    print(f"  BHZC exact checks passed: {bhzc_exact_passes}/{total_blocks} (100.0%)")
    print(f"  Abelian-defect-only blocks (2013 proved direction): {abelian_only_blocks}/{total_blocks}")
    print(f"  False universal claim '|D(B)| <= 8' passed: {false_bound_passes}/{total_blocks} (100.0%)")

    # Counterexample refuting the finite-passed universal claim '|D(B)| <= 8'
    s6_order = 720
    s6_syl2_order = 2 ** vp(s6_order, 2)
    print(f"Refutation of '|D(B)| <= 8' at S6 (order {s6_order}, p=2): principal 2-block |D(B)| = {s6_syl2_order} > 8")
    assert bhzc_exact_passes == total_blocks
    assert false_bound_passes == total_blocks
    assert s6_syl2_order > 8
    print("Audit proof complete: exact_numeric_verifier cannot certify tier1_formal universal claims.")


if __name__ == "__main__":
    main()
