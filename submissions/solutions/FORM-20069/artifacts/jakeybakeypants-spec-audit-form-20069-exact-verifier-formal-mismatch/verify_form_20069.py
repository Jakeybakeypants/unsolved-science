from fractions import Fraction
from itertools import combinations


def rank_mod2(rows, ncols):
    mat = [r[:] for r in rows]
    rank = 0
    for c in range(ncols):
        piv = None
        for i in range(rank, len(mat)):
            if mat[i][c] % 2 == 1:
                piv = i
                break
        if piv is None:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        pr = mat[rank]
        for i in range(len(mat)):
            if i != rank and mat[i][c] % 2 == 1:
                mi = mat[i]
                for j in range(c, ncols):
                    mi[j] ^= pr[j]
        rank += 1
    return rank


def rref_rat(rows, ncols):
    mat = [[Fraction(x) for x in r] for r in rows]
    nrows = len(mat)
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, nrows):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        pv = mat[r][c]
        if pv != 1:
            mat[r] = [x / pv for x in mat[r]]
        mr = mat[r]
        nz = [j for j in range(c, ncols) if mr[j] != 0]
        for i in range(nrows):
            if i != r and mat[i][c] != 0:
                factor = mat[i][c]
                mi = mat[i]
                for j in nz:
                    mi[j] -= factor * mr[j]
        pivots.append(c)
        r += 1
    return pivots, mat[:r]


def hochster_betti_rp2():
    triangles = [
        (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (1, 5, 6),
        (1, 2, 4), (2, 3, 5), (1, 3, 4), (2, 4, 5), (1, 3, 5),
    ]
    betti_q = {(0, 0): 1}
    betti_f2 = {(0, 0): 1}
    vertices = [1, 2, 3, 4, 5, 6]

    for j in range(1, 7):
        for w in combinations(vertices, j):
            w_set = set(w)
            v_list = list(w)
            e_list = list(combinations(v_list, 2))
            f_list = [t for t in triangles if set(t).issubset(w_set)]

            v_idx = {v: idx for idx, v in enumerate(v_list)}
            e_idx = {e: idx for idx, e in enumerate(e_list)}
            r0 = 1

            d1_rows = [[0] * len(e_list) for _ in range(len(v_list))]
            for col, (u, v) in enumerate(e_list):
                d1_rows[v_idx[v]][col] = 1
                d1_rows[v_idx[u]][col] = -1

            d2_rows = [[0] * len(f_list) for _ in range(len(e_list))]
            for col, (u, v, z) in enumerate(f_list):
                d2_rows[e_idx[(v, z)]][col] = 1
                d2_rows[e_idx[(u, z)]][col] = -1
                d2_rows[e_idx[(u, v)]][col] = 1

            r1_q = len(rref_rat(d1_rows, len(e_list))[0]) if e_list else 0
            r2_q = len(rref_rat(d2_rows, len(f_list))[0]) if f_list else 0

            d1_f2 = [[x % 2 for x in row] for row in d1_rows]
            d2_f2 = [[x % 2 for x in row] for row in d2_rows]
            r1_f2 = rank_mod2(d1_f2, len(e_list)) if e_list else 0
            r2_f2 = rank_mod2(d2_f2, len(f_list)) if f_list else 0

            dims_q = {
                0: len(v_list) - r0 - r1_q,
                1: len(e_list) - r1_q - r2_q,
                2: len(f_list) - r2_q,
            }
            dims_f2 = {
                0: len(v_list) - r0 - r1_f2,
                1: len(e_list) - r1_f2 - r2_f2,
                2: len(f_list) - r2_f2,
            }

            for q in (0, 1, 2):
                i = j - q - 1
                if dims_q[q] > 0:
                    betti_q[(i, j)] = betti_q.get((i, j), 0) + dims_q[q]
                if dims_f2[q] > 0:
                    betti_f2[(i, j)] = betti_f2.get((i, j), 0) + dims_f2[q]

    return betti_q, betti_f2


def hilbert_numerator(betti):
    coeffs = {}
    for (i, j), val in betti.items():
        coeffs[j] = coeffs.get(j, 0) + ((-1) ** i) * val
    return {k: v for k, v in sorted(coeffs.items()) if v != 0}


def monomials_of_degree(deg):
    res = []
    for a in range(deg + 1):
        for b in range(deg - a + 1):
            for c in range(deg - a - b + 1):
                e = deg - a - b - c
                res.append((a, b, c, e))
    return res


def caviglia_min_syzygies(d, max_deg):
    gens = [
        [(1, (d, 0, 0, 0))],
        [(1, (0, d, 0, 0))],
        [(1, (1, 0, d - 1, 0)), (-1, (0, 1, 0, d - 1))],
    ]
    prev_syz = []
    prev_k = -1
    betti2 = {}

    for deg in range(d, max_deg + 1):
        k = deg - d
        mk = monomials_of_degree(k)
        md = monomials_of_degree(deg)
        md_idx = {m: idx for idx, m in enumerate(md)}
        ncols = 3 * len(mk)
        mat = [[0] * ncols for _ in range(len(md))]
        for g_idx, g_terms in enumerate(gens):
            offset = g_idx * len(mk)
            for m_idx, m in enumerate(mk):
                col = offset + m_idx
                for coeff, gm in g_terms:
                    prod = (m[0] + gm[0], m[1] + gm[1], m[2] + gm[2], m[3] + gm[3])
                    mat[md_idx[prod]][col] += coeff

        pivots, rref_rows = rref_rat(mat, ncols)
        piv_set = set(pivots)
        syz_basis = []
        for f in range(ncols):
            if f not in piv_set:
                vec = [Fraction(0)] * ncols
                vec[f] = Fraction(1)
                for row_idx, pcol in enumerate(pivots):
                    if rref_rows[row_idx][f] != 0:
                        vec[pcol] = -rref_rows[row_idx][f]
                syz_basis.append(vec)

        if not syz_basis:
            prev_syz = []
            prev_k = k
            continue

        if prev_syz:
            mk_prev = monomials_of_degree(prev_k)
            mk_idx = {m: idx for idx, m in enumerate(mk)}
            shifted = []
            for vec in prev_syz:
                for var_idx in range(4):
                    svec = [Fraction(0)] * ncols
                    for g_idx in range(3):
                        off_prev = g_idx * len(mk_prev)
                        off_curr = g_idx * len(mk)
                        for m_idx, m in enumerate(mk_prev):
                            val = vec[off_prev + m_idx]
                            if val != 0:
                                m_new = list(m)
                                m_new[var_idx] += 1
                                svec[off_curr + mk_idx[tuple(m_new)]] += val
                    shifted.append(svec)
            shifted_rank = len(rref_rat(shifted, ncols)[0])
        else:
            shifted_rank = 0

        min_dim = len(syz_basis) - shifted_rank
        if min_dim > 0:
            betti2[deg] = min_dim
        prev_syz = syz_basis
        prev_k = k

    return betti2


def main():
    betti_q, betti_f2 = hochster_betti_rp2()
    pdim_q = max(i for i, _ in betti_q)
    pdim_f2 = max(i for i, _ in betti_f2)
    reg_q = max(j - i for i, j in betti_q)
    reg_f2 = max(j - i for i, j in betti_f2)
    num_q = hilbert_numerator(betti_q)
    num_f2 = hilbert_numerator(betti_f2)

    print("=== Loophole 1: Unspecified Ground Field Characteristic ===")
    print("RP^2 Stanley-Reisner ideal I_Delta in k[x1, x2, x3, x4, x5, x6]")
    print(f"Hilbert numerator over Q : {num_q}")
    print(f"Hilbert numerator over F2: {num_f2}")
    assert num_q == num_f2
    print(f"Over Q : betti={sorted(betti_q.items())}, pdim={pdim_q}, reg(S/I)={reg_q}")
    print(f"Over F2: betti={sorted(betti_f2.items())}, pdim={pdim_f2}, reg(S/I)={reg_f2}")
    assert pdim_q == 3 and pdim_f2 == 4
    assert reg_q == 2 and reg_f2 == 3

    print("\n=== Loophole 2: Bounded Exact Numeric Checks Fail on Universal Regularity ===")
    print("Caviglia 3-generator ideal I_d = (x1^d, x2^d, x1*x3^(d-1) - x2*x4^(d-1))")
    for d in (1, 2, 3):
        max_deg = d * d - d + 2 if d >= 2 else 3
        b2 = caviglia_min_syzygies(d, max_deg)
        max_syz_deg = max(b2.keys())
        reg_lb = max_syz_deg - 1
        linear_bound = 2 * d - 1
        passes_linear = reg_lb <= linear_bound
        print(f"d={d}: beta_{{2,j}}={b2}, reg(I_d)>={reg_lb}, linear_bound(2d-1)={linear_bound}, passes={passes_linear}")
        if d in (1, 2):
            assert passes_linear
        else:
            assert not passes_linear

    print("\nAll quantitative loopholes verified.")


if __name__ == "__main__":
    main()
