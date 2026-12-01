from fractions import Fraction


def check_planar_distance_loophole():
    # Universal claim: for all (x, y) in R^2, (x^2 - 2)^2 + (y^2 - 2)^2 >= 10^-6
    eps = Fraction(1, 1_000_000)
    rationals = sorted(
        {
            Fraction(p, q)
            for q in range(1, 11)
            for p in range(-3 * q, 3 * q + 1)
        }
    )
    sq_err = [(x * x - 2) ** 2 for x in rationals]
    total = 0
    passed = 0
    min_margin = None
    for ex in sq_err:
        for ey in sq_err:
            margin = ex + ey - eps
            total += 1
            if margin >= 0:
                passed += 1
            if min_margin is None or margin < min_margin:
                min_margin = margin

    cx = Fraction(99, 70)
    cy = Fraction(99, 70)
    counter_margin = (cx * cx - 2) ** 2 + (cy * cy - 2) ** 2 - eps

    print("=== Proof 1A: Exact Numeric Verification vs Universal Claim ===")
    print(f"Grid points tested (exact Fraction, q <= 10): {total}")
    print(f"Exact passes: {passed}/{total} ({100.0 * passed / total:.2f}%)")
    print(f"Minimum margin on grid: {min_margin} (~{float(min_margin):.6f})")
    print(
        f"Counterexample (99/70, 99/70) exact margin: {counter_margin} "
        f"(~{float(counter_margin):.9e})"
    )
    assert passed == total
    assert min_margin > 0
    assert counter_margin < 0


def count_lattice_points_simplex(a, b, r):
    # T = conv{(0,0,0), (1,0,0), (0,1,0), (a,b,r)} with a >= 0, b >= 0, r >= 1
    interior = 0
    boundary = 0
    max_x = max(1, a)
    max_y = max(1, b)
    for x in range(0, max_x + 1):
        for y in range(0, max_y + 1):
            for z in range(0, r + 1):
                l3 = Fraction(z, r)
                l1 = Fraction(x) - a * l3
                l2 = Fraction(y) - b * l3
                l0 = Fraction(1) - l1 - l2 - l3
                coords = (l0, l1, l2, l3)
                if all(c >= 0 for c in coords):
                    if all(c > 0 for c in coords):
                        interior += 1
                    else:
                        boundary += 1
    return interior, boundary


def check_reeve_tetrahedra_loophole():
    # Pick-type volume surrogate calibrated on height-1 lattice tetrahedra:
    # V_pred = (I + B/2 - 1) / 6
    h1_total = 0
    h1_pass = 0
    for a in range(0, 6):
        for b in range(0, 6):
            i_cnt, b_cnt = count_lattice_points_simplex(a, b, 1)
            v_exact = Fraction(1, 6)
            v_pred = Fraction(i_cnt + Fraction(b_cnt, 2) - 1, 6)
            h1_total += 1
            if v_exact == v_pred:
                h1_pass += 1

    assert h1_pass == h1_total

    worst_r = 1
    max_rel_err_vs_exact = Fraction(0)
    max_pred_err_factor = Fraction(0)
    for r in range(2, 51):
        ir, br = count_lattice_points_simplex(1, 1, r)
        v_exact = Fraction(r, 6)
        v_pred = Fraction(ir + Fraction(br, 2) - 1, 6)
        rel_err = abs(v_exact - v_pred) / v_exact
        pred_factor = abs(v_exact - v_pred) / v_pred
        if rel_err > max_rel_err_vs_exact:
            max_rel_err_vs_exact = rel_err
            max_pred_err_factor = pred_factor
            worst_r = r
        assert ir == 0 and br == 4 and v_exact != v_pred

    print("\n=== Proof 1B: 3D Discrete Geometry (Reeve Tetrahedra) ===")
    print(
        f"Height r=1 family (a,b in 0 to 5): {h1_pass}/{h1_total} exact matches "
        f"(error = 0)"
    )
    print(
        f"Reeve tetrahedra r in [2, 50]: all have I=0, B=4, pred V=1/6, "
        f"exact V(r={worst_r})={Fraction(worst_r, 6)}, "
        f"relative error vs exact={float(max_rel_err_vs_exact) * 100:.2f}% "
        f"({float(max_pred_err_factor) * 100:.0f}% vs predicted)"
    )


def check_spec_structure():
    spec = {
        "id": "FORM-21330",
        "title": "On the open problem OQ. 528",
        "statement": (
            "Peer-reviewed open frontier (2001, 0 citations) in Mathematics \u203a "
            "Geometry & Topology. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
        "verification": {
            "tier": "tier1_formal",
            "adapter": "exact_numeric_verifier",
            "verifier_repo": "verifiers/pending/form-21330",
            "criteria": (
                "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation, submitted via reproducible PR."
            ),
            "compute_runs_on": "contributor_local",
        },
    }
    stmt = spec["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "prove"]
    hits = [t for t in math_tokens if t in stmt.lower()]
    v = spec["verification"]
    print("\n=== Proof 2: Spec Structural Audit (FORM-21330) ===")
    print(f"Statement length: {len(stmt)} chars; math predicate tokens found: {len(hits)}")
    print(f"Verifier repo status: {v['verifier_repo']} (pending)")
    print(
        f"Tier/adapter mismatch: tier={v['tier']} paired with "
        f"adapter={v['adapter']} and disjunctive 'or' criteria"
    )
    print(f"Compute location: {v['compute_runs_on']}")
    assert len(hits) == 0
    assert "pending/" in v["verifier_repo"]
    assert v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"


if __name__ == "__main__":
    check_planar_distance_loophole()
    check_reeve_tetrahedra_loophole()
    check_spec_structure()
    print("\nAUDIT RESULT: CONFIRMED SPECIFICATION LOOPHOLES IN FORM-21330")
