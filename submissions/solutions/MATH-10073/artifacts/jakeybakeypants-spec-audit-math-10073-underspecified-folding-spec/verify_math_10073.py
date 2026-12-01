import itertools
import math


def non_crossing(pairs):
    """Return True iff no two intervals (min(a,b), max(a,b)) properly interleave."""
    norm = [(min(a, b), max(a, b)) for a, b in pairs]
    for i in range(len(norm)):
        a1, b1 = norm[i]
        for j in range(i + 1, len(norm)):
            a2, b2 = norm[j]
            if (a1 < a2 < b1 < b2) or (a2 < a1 < b2 < b1):
                return False
    return True


def enumerate_1d_folding_variants(n):
    """Exact counts for distinct 1D folding interpretations of n stamps."""
    stamp_foldings = []
    open_meanders = []

    for h in itertools.permutations(range(n)):
        odd_pairs = [(h[i], h[i + 1]) for i in range(0, n - 1, 2)]
        even_pairs = [(h[i], h[i + 1]) for i in range(1, n - 1, 2)]
        if non_crossing(odd_pairs) and non_crossing(even_pairs):
            stamp_foldings.append(h)
            left_ok = all(not (min(a, b) < h[0] < max(a, b)) for a, b in even_pairs)
            end_pairs = even_pairs if (n % 2 == 0) else odd_pairs
            right_ok = all(not (min(a, b) < h[n - 1] < max(a, b)) for a, b in end_pairs)
            if left_ok and right_ok:
                open_meanders.append(h)

    def flip(h):
        return tuple(n - 1 - x for x in h)

    def rev(h):
        return tuple(reversed(h))

    stamp_flip_orbits = {min(h, flip(h)) for h in stamp_foldings}
    stamp_unlabeled_orbits = {
        min(h, flip(h), rev(h), flip(rev(h))) for h in stamp_foldings
    }
    mv_patterns = 2 ** (n - 1)

    return {
        "labeled_stamp_foldings": len(stamp_foldings),
        "flip_reduced_stamp_foldings": len(stamp_flip_orbits),
        "unlabeled_stamp_foldings": len(stamp_unlabeled_orbits),
        "labeled_open_meanders": len(open_meanders),
        "valid_1d_mv_patterns": mv_patterns,
    }


def enumerate_2x2_map_folding():
    """Exact counts for distinct 2x2 map folding interpretations."""
    # Squares in cyclic order: 0=(0,0), 1=(1,0), 2=(1,1), 3=(0,1)
    valid_stackings = []
    for h in itertools.permutations(range(4)):
        x1_pairs = [(h[0], h[1]), (h[3], h[2])]
        y1_pairs = [(h[0], h[3]), (h[1], h[2])]
        if non_crossing(x1_pairs) and non_crossing(y1_pairs):
            valid_stackings.append(h)

    # D4 symmetry of 2x2 square + top-bottom flip
    d4_perms = [
        (0, 1, 2, 3), (1, 2, 3, 0), (2, 3, 0, 1), (3, 0, 1, 2),
        (0, 3, 2, 1), (1, 0, 3, 2), (2, 1, 0, 3), (3, 2, 1, 0),
    ]
    unlabeled_orbits = set()
    for h in valid_stackings:
        equivalents = []
        for p in d4_perms:
            permuted = tuple(h[idx] for idx in p)
            equivalents.append(permuted)
            equivalents.append(tuple(3 - x for x in permuted))
        unlabeled_orbits.add(min(equivalents))

    # 4 creases around central vertex; Maekawa's theorem requires |M - V| == 2
    valid_mv = 0
    for mask in range(16):
        m_count = bin(mask).count("1")
        v_count = 4 - m_count
        if abs(m_count - v_count) == 2:
            valid_mv += 1

    return {
        "labeled_2x2_stackings": len(valid_stackings),
        "unlabeled_2x2_stackings": len(unlabeled_orbits),
        "valid_2x2_mv_patterns": valid_mv,
        "total_2x2_mv_assignments": 16,
    }


def main():
    print("=== MATH-10073 Spec Audit Quantitative Repro ===")
    print("1) Unidentifiable Target Observable (1D Stamp & Meander Folding, n = 1 to 7):")
    header = (
        f"{'n':>2} | {'LabeledStamp':>12} | {'FlipReduced':>11} | "
        f"{'Unlabeled':>9} | {'OpenMeander':>11} | {'1D_MV_Patterns':>14}"
    )
    print(header)
    print("-" * len(header))
    for n in range(1, 8):
        res = enumerate_1d_folding_variants(n)
        print(
            f"{n:>2} | {res['labeled_stamp_foldings']:>12} | "
            f"{res['flip_reduced_stamp_foldings']:>11} | "
            f"{res['unlabeled_stamp_foldings']:>9} | "
            f"{res['labeled_open_meanders']:>11} | "
            f"{res['valid_1d_mv_patterns']:>14}"
        )

    res_n4 = enumerate_1d_folding_variants(4)
    distinct_n4 = len(set(res_n4.values()))
    print(f"\nAt n=4 alone, 5 standard interpretations yield {distinct_n4} distinct integers: {res_n4}")
    assert res_n4["labeled_stamp_foldings"] == 16
    assert res_n4["flip_reduced_stamp_foldings"] == 8
    assert res_n4["unlabeled_stamp_foldings"] == 5
    assert res_n4["labeled_open_meanders"] == 6
    assert res_n4["valid_1d_mv_patterns"] == 8

    res_2x2 = enumerate_2x2_map_folding()
    print("\n2) 2D Map Folding (2x2 grid) Ambiguity:")
    print(f"   {res_2x2}")
    assert res_2x2["labeled_2x2_stackings"] == 8
    assert res_2x2["unlabeled_2x2_stackings"] == 1
    assert res_2x2["valid_2x2_mv_patterns"] == 8

    print("\n3) Finite-Case Verification Loophole:")
    print("   verification.tier='tier1_formal' vs verification.adapter='exact_numeric_verifier'")
    print("   verification.criteria allows 'exact algebraic/numeric verification', which passes on")
    print("   finite n (e.g. n<=7 in <0.1s) without proving any general-n asymptotic or P-vs-NP result.")
    print("   Total permutations checked across n=1 to 7:", sum(math.factorial(k) for k in range(1, 8)))


if __name__ == "__main__":
    main()
