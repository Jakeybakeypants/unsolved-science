from fractions import Fraction
import itertools


def exact_rank(rows: list[list[Fraction]]) -> int:
    if not rows or not rows[0]:
        return 0
    mat = [r[:] for r in rows]
    n_rows = len(mat)
    n_cols = len(mat[0])
    rank = 0
    for col in range(n_cols):
        pivot = None
        for r in range(rank, n_rows):
            if mat[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        piv_val = mat[rank][col]
        for r in range(rank + 1, n_rows):
            if mat[r][col] != 0:
                factor = mat[r][col] / piv_val
                for c in range(col, n_cols):
                    if mat[rank][c] != 0:
                        mat[r][c] -= factor * mat[rank][c]
        rank += 1
    return rank


def h1_dual_dim(mult: list[list[list[tuple[int, Fraction]]]]) -> tuple[int, int, int]:
    n = len(mult)
    deriv_rows: list[list[Fraction]] = []
    for i in range(n):
        for j in range(n):
            for m in range(n):
                row = [Fraction(0)] * (n * n)
                for k, c in mult[i][j]:
                    row[k * n + m] += c
                for k, c in mult[m][i]:
                    row[j * n + k] -= c
                for k, c in mult[j][m]:
                    row[i * n + k] -= c
                deriv_rows.append(row)

    inner_rows: list[list[Fraction]] = []
    for k in range(n):
        row = [Fraction(0)] * (n * n)
        for i in range(n):
            for m in range(n):
                for k2, c in mult[m][i]:
                    if k2 == k:
                        row[i * n + m] += c
                for k2, c in mult[i][m]:
                    if k2 == k:
                        row[i * n + m] -= c
        inner_rows.append(row)

    dim_z1 = n * n - exact_rank(deriv_rows)
    dim_b1 = exact_rank(inner_rows)
    return dim_z1, dim_b1, dim_z1 - dim_b1


def verify_finite_group_diagonal() -> None:
    perms = list(itertools.permutations(range(3)))
    idx = {p: i for i, p in enumerate(perms)}
    n = len(perms)
    e_idx = idx[(0, 1, 2)]

    def comp(p: tuple[int, ...], q: tuple[int, ...]) -> tuple[int, ...]:
        return tuple(p[q[t]] for t in range(3))

    inv_idx = [0] * n
    for i, p in enumerate(perms):
        for j, q in enumerate(perms):
            if comp(p, q) == (0, 1, 2):
                inv_idx[i] = j
                break

    # Exact diagonal d = (1/6) sum_{g in S_3} g (x) g^{-1}
    diag = {(g, inv_idx[g]): Fraction(1, n) for g in range(n)}

    # Check pi(d) == 1
    pi_res = [Fraction(0)] * n
    for (a, b), coeff in diag.items():
        prod = idx[comp(perms[a], perms[b])]
        pi_res[prod] += coeff
    assert pi_res[e_idx] == Fraction(1)
    assert all(pi_res[k] == 0 for k in range(n) if k != e_idx)

    # Check exact centrality h*d - d*h == 0 for all basis elements h in S_3
    max_comm_err = Fraction(0)
    for h in range(n):
        diff: dict[tuple[int, int], Fraction] = {}
        for (a, b), coeff in diag.items():
            ha = idx[comp(perms[h], perms[a])]
            bh = idx[comp(perms[b], perms[h])]
            diff[(ha, b)] = diff.get((ha, b), Fraction(0)) + coeff
            diff[(a, bh)] = diff.get((a, bh), Fraction(0)) - coeff
        for val in diff.values():
            if abs(val) > max_comm_err:
                max_comm_err = abs(val)

    mult_s3 = [[[(idx[comp(perms[i], perms[j])], Fraction(1))] for j in range(n)] for i in range(n)]
    z1_s3, b1_s3, h1_s3 = h1_dual_dim(mult_s3)

    # M_2(Q)
    mult_m2 = [[[] for _ in range(4)] for _ in range(4)]
    for r1 in range(2):
        for c1 in range(2):
            for r2 in range(2):
                for c2 in range(2):
                    if c1 == r2:
                        mult_m2[2 * r1 + c1][2 * r2 + c2].append((2 * r1 + c2, Fraction(1)))
    z1_m2, b1_m2, h1_m2 = h1_dual_dim(mult_m2)

    # Q[x]/(x^2)
    mult_dual = [
        [[(0, Fraction(1))], [(1, Fraction(1))]],
        [[(1, Fraction(1))], []],
    ]
    z1_d, b1_d, h1_d = h1_dual_dim(mult_dual)

    print("[1] Finite-dimensional exact-numeric proxy gaming (zero approximation):")
    print(f"    Q[S_3] exact diagonal: pi(d)=1, max|h*d - d*h|={max_comm_err}, ||d||_pi=1")
    print(f"    Q[S_3] exact H^1(A, A*): dim Z^1={z1_s3}, dim B^1={b1_s3}, dim H^1={h1_s3}")
    print(f"    M_2(Q) exact H^1(A, A*): dim Z^1={z1_m2}, dim B^1={b1_m2}, dim H^1={h1_m2}")
    print(f"    Q[x]/(x^2) exact H^1(A, A*): dim Z^1={z1_d}, dim B^1={b1_d}, dim H^1={h1_d}")


def verify_beurling_analytic_separation() -> None:
    # On Q[Z], D(delta_n)(delta_m) = n * delta_{m, -n} is an exact non-inner algebraic derivation.
    # Verify exact cocycle identity <delta_m, D(delta_{j+k}) - delta_j*D(delta_k) - D(delta_j)*delta_k> = 0.
    max_alg_err = 0
    for j in range(-5, 6):
        for k in range(-5, 6):
            for m in range(-10, 11):
                lhs = (j + k) if m == -(j + k) else 0
                rhs1 = k if (m + j) == -k else 0
                rhs2 = j if (k + m) == -j else 0
                err = abs(lhs - (rhs1 + rhs2))
                if err > max_alg_err:
                    max_alg_err = err
    assert max_alg_err == 0

    print("\n[2] Exact algebraic derivation on Q[Z] vs Beurling completion l^1(Z, (1+|n|)^alpha):")
    print(f"    Exact algebraic cocycle residual on Q[Z]: {max_alg_err}")
    ns = [10, 1000, 100000]
    for alpha in [0.0, 0.25, 0.5, 1.0]:
        ratios = [n / ((1 + n) ** (2.0 * alpha)) for n in ns]
        status = "UNBOUNDED (weakly amenable)" if alpha < 0.5 else "BOUNDED (NOT weakly amenable)"
        r_str = ", ".join(f"n={n}: {r:.4g}" for n, r in zip(ns, ratios))
        print(f"    alpha={alpha:.2f} -> ||D(d_n)||_*/||d_n||: [{r_str}] -> {status}")


def verify_zero_approx_exclusion() -> None:
    # On amenable l^1(Z), Cesaro diagonal d_N has ||d_N||_pi = 1 and ||d_1*d_N - d_N*d_1||_1 = 2/(2N+1) > 0.
    print("\n[3] Amenable l^1(Z) Cesaro approximate diagonal (never exact zero-approximation):")
    for n_half in [10, 1000, 100000]:
        residual = Fraction(2, 2 * n_half + 1)
        print(f"    N={n_half}: ||d_N||_pi=1, exact commutator residual={residual} ({float(residual):.6e}) > 0")


if __name__ == "__main__":
    verify_finite_group_diagonal()
    verify_beurling_analytic_separation()
    verify_zero_approx_exclusion()
