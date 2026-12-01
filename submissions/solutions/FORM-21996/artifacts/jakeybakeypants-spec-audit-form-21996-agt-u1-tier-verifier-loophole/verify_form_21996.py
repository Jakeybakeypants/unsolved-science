from fractions import Fraction


def partitions(n, max_part=None):
    if max_part is None:
        max_part = n
    if n == 0:
        return [()]
    res = []
    for first in range(min(n, max_part), 0, -1):
        for tail in partitions(n - first, first):
            res.append((first,) + tail)
    return res


def transpose_partition(lam):
    if not lam:
        return ()
    return tuple(sum(1 for r in lam if r >= j) for j in range(1, lam[0] + 1))


def add_term(poly, key, coeff):
    if coeff == 0:
        return
    new_val = poly.get(key, Fraction(0)) + coeff
    if new_val == 0:
        poly.pop(key, None)
    else:
        poly[key] = new_val


def apply_neg_mode(k, state):
    if not state or k >= state[0]:
        return {(k,) + state: Fraction(1)}
    b1 = state[0]
    rest = state[1:]
    res = {}
    for sub, coeff in apply_neg_mode(k, rest).items():
        for full, c2 in apply_neg_mode(b1, sub).items():
            add_term(res, full, coeff * c2)
    for full, c2 in apply_neg_mode(k + b1, rest).items():
        add_term(res, full, Fraction(b1 - k) * c2)
    return res


def apply_pos_mode(m, state, c, delta):
    if not state:
        return {}
    b1 = state[0]
    rest = state[1:]
    res = {}
    for sub, coeff in apply_pos_mode(m, rest, c, delta).items():
        for full, c2 in apply_neg_mode(b1, sub).items():
            add_term(res, full, coeff * c2)
    if m > b1:
        for full, coeff in apply_pos_mode(m - b1, rest, c, delta).items():
            add_term(res, full, Fraction(m + b1) * coeff)
    elif m == b1:
        factor = Fraction(2 * m) * (delta + sum(rest)) + c * Fraction(m * (m * m - 1), 12)
        add_term(res, rest, factor)
    else:
        for full, coeff in apply_neg_mode(b1 - m, rest).items():
            add_term(res, full, Fraction(m + b1) * coeff)
    return res


def virasoro_inner(lam, mu, c, delta):
    poly = {mu: Fraction(1)}
    for m in lam:
        next_poly = {}
        for state, coeff in poly.items():
            for new_state, c2 in apply_pos_mode(m, state, c, delta).items():
                add_term(next_poly, new_state, coeff * c2)
        poly = next_poly
    return poly.get((), Fraction(0))


def ope_coeff(lam, delta, delta_ext_near, delta_ext_far):
    p = delta - delta_ext_far - delta_ext_near
    val = Fraction(1)
    for m in reversed(lam):
        val *= p + Fraction(m + 1) * delta_ext_near
        p += m
    return val


def solve_linear(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            raise ValueError("Singular Gram matrix")
        M[col], M[pivot] = M[pivot], M[col]
        piv_val = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= piv_val
        for r in range(n):
            if r != col and M[r][col] != 0:
                factor = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= factor * M[col][j]
    return [M[i][n] for i in range(n)]


def virasoro_block(c, d1, d2, d3, d4, d_int, max_order):
    coeffs = [Fraction(1)]
    for n in range(1, max_order + 1):
        parts = partitions(n)
        k = len(parts)
        G = [[virasoro_inner(parts[i], parts[j], c, d_int) for j in range(k)] for i in range(k)]
        g_left = [ope_coeff(lam, d_int, d3, d4) for lam in parts]
        g_right = [ope_coeff(lam, d_int, d2, d1) for lam in parts]
        x = solve_linear(G, g_right)
        coeffs.append(sum(g_left[i] * x[i] for i in range(k)))
    return coeffs


def diagram_pairs(n):
    pairs = []
    for n1 in range(n + 1):
        n2 = n - n1
        for y1 in partitions(n1):
            for y2 in partitions(n2):
                pairs.append((y1, y2))
    return pairs


def arm(W, i, j):
    row_len = W[i - 1] if i <= len(W) else 0
    return row_len - j


def leg(W_T, i, j):
    col_len = W_T[j - 1] if j <= len(W_T) else 0
    return col_len - i


def nekrasov_u2(b, a, alphas, max_order, filter_fn=None):
    Q = b + Fraction(1) / b
    a_vec = (a, -a)
    a1, a2, a3, a4 = alphas
    mus = (
        a1 + a2 - Q / 2,
        -a1 + a2 + Q / 2,
        a3 + a4 - Q / 2,
        a3 - a4 + Q / 2,
    )
    coeffs = []
    for n in range(max_order + 1):
        total = Fraction(0)
        for y1, y2 in diagram_pairs(n):
            if filter_fn is not None and not filter_fn(y1, y2):
                continue
            ys = (y1, y2)
            yts = (transpose_partition(y1), transpose_partition(y2))
            num = Fraction(1)
            for r in range(2):
                yr = ys[r]
                for i, row_len in enumerate(yr, start=1):
                    for j in range(1, row_len + 1):
                        phi = a_vec[r] + (i - 1) * b + (j - 1) / b
                        for mu in mus:
                            num *= phi + mu
            den = Fraction(1)
            for r in range(2):
                yr = ys[r]
                for i, row_len in enumerate(yr, start=1):
                    for j in range(1, row_len + 1):
                        for p in range(2):
                            E = (
                                (a_vec[r] - a_vec[p])
                                - b * leg(yts[p], i, j)
                                + (arm(yr, i, j) + 1) / b
                            )
                            den *= E * (Q - E)
            total += num / den
        coeffs.append(total)
    return coeffs


def u1_factor_coeffs(nu, max_order):
    coeffs = [Fraction(1)]
    for k in range(1, max_order + 1):
        coeffs.append(coeffs[-1] * (nu - (k - 1)) / (-k))
    return coeffs


def series_mul(a_ser, b_ser, max_order):
    out = [Fraction(0)] * (max_order + 1)
    for i in range(max_order + 1):
        for j in range(max_order + 1 - i):
            out[i + j] += a_ser[i] * b_ser[j]
    return out


def global_sl2_block(d1, d2, d3, d4, d_int, max_order):
    A = d_int + d2 - d1
    B = d_int + d3 - d4
    C = 2 * d_int
    coeffs = [Fraction(1)]
    for k in range(max_order):
        coeffs.append(coeffs[-1] * (A + k) * (B + k) / ((C + k) * (k + 1)))
    return coeffs


def main():
    max_order = 3
    b = Fraction(2, 3)
    Q = b + Fraction(1) / b
    c = 1 + 6 * Q * Q
    a = Fraction(5, 7)
    d_int = Q * Q / 4 - a * a
    alphas = (Fraction(1, 3), Fraction(1, 5), Fraction(2, 7), Fraction(3, 5))
    ds = tuple(al * (Q - al) for al in alphas)

    f_vir = virasoro_block(c, ds[0], ds[1], ds[2], ds[3], d_int, max_order)
    z_u2 = nekrasov_u2(b, a, alphas, max_order)
    u1 = u1_factor_coeffs(2 * alphas[1] * alphas[2], max_order)
    z_reconstructed = series_mul(u1, f_vir, max_order)

    print("=== FORM-21996 Exact Rational Verification Audit (Zero Approximation) ===")
    print(f"Parameters: b={b}, Q={Q}, c={c}, Delta={d_int}")
    print("1. Exact AGT identity Z_U2(q) == (1-q)^(2*alpha2*alpha3) * F_Vir(q):")
    for n in range(max_order + 1):
        diff = z_u2[n] - z_reconstructed[n]
        assert diff == 0
        print(f"   q^{n}: |Z_U2 - (1-q)^nu * F_Vir| = {diff}")

    print("\n2. Observable ambiguity (U(2) Nekrasov vs Virasoro block & Weyl branch):")
    alphas_weyl = (alphas[0], Q - alphas[1], alphas[2], alphas[3])
    ds_weyl = tuple(al * (Q - al) for al in alphas_weyl)
    f_vir_weyl = virasoro_block(c, ds_weyl[0], ds_weyl[1], ds_weyl[2], ds_weyl[3], d_int, max_order)
    z_u2_weyl = nekrasov_u2(b, a, alphas_weyl, max_order)
    for n in range(max_order + 1):
        assert f_vir_weyl[n] == f_vir[n]
        if n >= 1:
            assert z_u2[n] != f_vir[n]
            assert z_u2_weyl[n] != z_u2[n]
        print(
            f"   q^{n}: |Z_U2 - F_Vir| = {abs(z_u2[n] - f_vir[n])}, "
            f"|F_Vir_weyl - F_Vir| = {abs(f_vir_weyl[n] - f_vir[n])}, "
            f"|Z_U2_weyl - Z_U2| = {abs(z_u2_weyl[n] - z_u2[n])}"
        )

    print("\n3. Tier/verifier mismatch (finite-order truncation passes n<=2, fails n=3):")
    z_trunc = nekrasov_u2(
        b, a, alphas, max_order, filter_fn=lambda y1, y2: max(sum(y1), sum(y2)) <= 2
    )
    for n in range(max_order + 1):
        err = abs(z_trunc[n] - z_u2[n])
        if n <= 2:
            assert err == 0
        else:
            assert err > 0
        print(f"   q^{n}: |Z_trunc(max|Y|<=2) - Z_U2| = {err}")

    print("\n4. Locus overfitting (global SL(2,R) block exact on vacuum-external locus, fails generically):")
    d_loc = (Fraction(0), d_int, d_int, Fraction(0))
    f_vir_loc = virasoro_block(c, d_loc[0], d_loc[1], d_loc[2], d_loc[3], d_int, max_order)
    f_sl2_loc = global_sl2_block(d_loc[0], d_loc[1], d_loc[2], d_loc[3], d_int, max_order)
    f_sl2_gen = global_sl2_block(ds[0], ds[1], ds[2], ds[3], d_int, max_order)
    for n in range(max_order + 1):
        err_loc = abs(f_sl2_loc[n] - f_vir_loc[n])
        err_gen = abs(f_sl2_gen[n] - f_vir[n])
        assert err_loc == 0
        if n <= 1:
            assert err_gen == 0
        else:
            assert err_gen > 0
        print(f"   q^{n}: |F_SL2 - F_Vir| on locus = {err_loc}, on generic = {err_gen}")


if __name__ == "__main__":
    main()
