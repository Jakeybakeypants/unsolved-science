from fractions import Fraction
import math


def walsh_value(k: int, i: int, m: int) -> int:
    """Exact value (+1 or -1) of Paley-Walsh function w_k on dyadic cell i of 2^m."""
    parity = 0
    for j in range(m):
        if (k >> j) & 1:
            bit_i = (i >> (m - 1 - j)) & 1
            parity ^= bit_i
    return -1 if parity else 1


def measure_walsh_coords(indices: list[int], d: int, m: int) -> list[Fraction]:
    """Exact rational vector measure nu_k(E) = int_E w_k(x) dx for 0 <= k < d."""
    total_cells = 1 << m
    coords = []
    for k in range(d):
        s = 0
        for i in indices:
            s += walsh_value(k, i, m)
        coords.append(Fraction(s, total_cells))
    return coords


def l2_sq_dist(u: list[Fraction], v: list[Fraction]) -> Fraction:
    return sum((a - b) * (a - b) for a, b in zip(u, v))


def main() -> None:
    print("FORM-21205 Spec Audit: exact_numeric_verifier vs Vector Measure Range")
    print("=" * 72)

    m = 6
    total_cells = 1 << m
    all_cells = list(range(total_cells))

    full_vec = measure_walsh_coords(all_cells, total_cells, m)
    midpoint_full = [c * Fraction(1, 2) for c in full_vec]

    rademacher_sets = []
    for n in range(m):
        e_n = [i for i in all_cells if ((i >> (m - 1 - n)) & 1) == 0]
        rademacher_sets.append(e_n)

    print("\n[1] Finite-dimensional projection blindness (L^2 / l^2 counterexample):")
    for d in (2, 4, 8, 16, 32):
        n = 0
        while (1 << n) < d:
            n += 1
        proj_e_n = measure_walsh_coords(rademacher_sets[n], d, m)
        proj_mid = midpoint_full[:d]
        proj_dist_sq = l2_sq_dist(proj_e_n, proj_mid)

        full_e_n = measure_walsh_coords(rademacher_sets[n], total_cells, m)
        true_dist_sq = l2_sq_dist(full_e_n, midpoint_full)

        print(
            f"  d={d:2d}: n={n} -> ||P_d(nu(E_n)) - P_d(mid)||^2 = {proj_dist_sq} "
            f"(proj hits midpoint!), true ||nu(E_n) - mid||^2 = {true_dist_sq} "
            f"(dist = {float(math.sqrt(true_dist_sq)):.4f})"
        )
        assert proj_dist_sq == Fraction(0)
        assert true_dist_sq == Fraction(1, 4)

    pair_dists_sq = set()
    for a in range(m):
        va = measure_walsh_coords(rademacher_sets[a], total_cells, m)
        for b in range(a + 1, m):
            vb = measure_walsh_coords(rademacher_sets[b], total_cells, m)
            pair_dists_sq.add(l2_sq_dist(va, vb))
    print(
        f"  Pairwise ||nu(E_a) - nu(E_b)||^2 for 0 <= a < b < {m}: "
        f"{[str(x) for x in sorted(pair_dists_sq)]} "
        f"(dist = {math.sqrt(float(next(iter(pair_dists_sq)))):.6f}, non-compact)"
    )
    assert pair_dists_sq == {Fraction(1, 2)}

    d_test = 8
    collapsed = [
        measure_walsh_coords(rademacher_sets[n], d_test, m) for n in (3, 4, 5)
    ]
    assert collapsed[0] == collapsed[1] == collapsed[2]
    print(
        f"  At d={d_test}, distinct sets E_3, E_4, E_5 collapse to identical "
        f"vector {collapsed[0][:4]} (plus zeros)."
    )

    print("\n[2] Finite-atom discretization error on valid 1D Lyapunov measure:")
    for n_atoms in (3, 5, 11, 25):
        best_gap = min(
            abs(Fraction(k, n_atoms) - Fraction(1, 2)) for k in range(n_atoms + 1)
        )
        print(
            f"  N={n_atoms:2d} atoms: exact numeric gap to convexity at 1/2 is "
            f"{best_gap} = {float(best_gap):.6f} > 0"
        )
        assert best_gap == Fraction(1, 2 * n_atoms)

    print("\nConclusion: exact_numeric_verifier cannot certify or refute universal")
    print("theorems on ranges of infinite-dimensional / atomless vector measures.")


if __name__ == "__main__":
    main()
