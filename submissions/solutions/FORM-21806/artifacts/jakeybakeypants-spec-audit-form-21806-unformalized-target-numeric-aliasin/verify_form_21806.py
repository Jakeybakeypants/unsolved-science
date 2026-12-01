from math import comb


def poly_mul(a: list[dict], b: list[dict], max_deg: int) -> list[dict]:
    res = [{} for _ in range(max_deg + 1)]
    for da, dict_a in enumerate(a):
        if not dict_a:
            continue
        for db, dict_b in enumerate(b):
            dc = da + db
            if dc > max_deg or not dict_b:
                continue
            target = res[dc]
            for ka, va in dict_a.items():
                for kb, vb in dict_b.items():
                    if isinstance(ka, tuple):
                        kc = (ka[0] + kb[0], ka[1] + kb[1])
                    else:
                        kc = ka + kb
                    target[kc] = target.get(kc, 0) + va * vb
    return [{k: v for k, v in d.items() if v != 0} for d in res]


def inv_linear_1d(charge: int, power: int, max_deg: int) -> list[dict]:
    res = [{} for _ in range(max_deg + 1)]
    for k in range(max_deg + 1):
        res[k][k * charge] = comb(k + power - 1, power - 1)
    return res


def inv_linear_2d(c1: int, c2: int, power: int, max_deg: int) -> list[dict]:
    res = [{} for _ in range(max_deg + 1)]
    for k in range(max_deg + 1):
        res[k][(k * c1, k * c2)] = comb(k + power - 1, power - 1)
    return res


def higgs_u1(nf: int, max_deg: int) -> list[int]:
    pos = inv_linear_1d(1, nf, max_deg)
    neg = inv_linear_1d(-1, nf, max_deg)
    denom = poly_mul(pos, neg, max_deg)
    fterm = [{} for _ in range(max_deg + 1)]
    fterm[0][0] = 1
    if max_deg >= 2:
        fterm[2][0] = -1
    series = poly_mul(denom, fterm, max_deg)
    return [series[d].get(0, 0) for d in range(max_deg + 1)]


def higgs_su2(nf: int, max_deg: int) -> list[int]:
    pos = inv_linear_1d(1, 2 * nf, max_deg)
    neg = inv_linear_1d(-1, 2 * nf, max_deg)
    denom = poly_mul(pos, neg, max_deg)
    haar = [{} for _ in range(max_deg + 1)]
    haar[0] = {0: 2, 2: -1, -2: -1}
    f1 = [{} for _ in range(max_deg + 1)]
    f1[0] = {0: 1}
    if max_deg >= 2:
        f1[2] = {0: -1}
    f2 = [{} for _ in range(max_deg + 1)]
    f2[0] = {0: 1}
    if max_deg >= 2:
        f2[2] = {2: -1, -2: -1}
    if max_deg >= 4:
        f2[4] = {0: 1}
    num = poly_mul(haar, poly_mul(f1, f2, max_deg), max_deg)
    series = poly_mul(denom, num, max_deg)
    out = []
    for d in range(max_deg + 1):
        c = series[d].get(0, 0)
        assert c % 2 == 0
        out.append(c // 2)
    return out


def higgs_u2(nf: int, max_deg: int) -> list[int]:
    p1 = inv_linear_2d(1, 0, nf, max_deg)
    n1 = inv_linear_2d(-1, 0, nf, max_deg)
    p2 = inv_linear_2d(0, 1, nf, max_deg)
    n2 = inv_linear_2d(0, -1, nf, max_deg)
    denom = poly_mul(poly_mul(p1, n1, max_deg), poly_mul(p2, n2, max_deg), max_deg)
    haar = [{} for _ in range(max_deg + 1)]
    haar[0] = {(0, 0): 2, (1, -1): -1, (-1, 1): -1}
    f_diag = [{} for _ in range(max_deg + 1)]
    f_diag[0] = {(0, 0): 1}
    if max_deg >= 2:
        f_diag[2] = {(0, 0): -2}
    if max_deg >= 4:
        f_diag[4] = {(0, 0): 1}
    f_off = [{} for _ in range(max_deg + 1)]
    f_off[0] = {(0, 0): 1}
    if max_deg >= 2:
        f_off[2] = {(1, -1): -1, (-1, 1): -1}
    if max_deg >= 4:
        f_off[4] = {(0, 0): 1}
    num = poly_mul(haar, poly_mul(f_diag, f_off, max_deg), max_deg)
    series = poly_mul(denom, num, max_deg)
    out = []
    for d in range(max_deg + 1):
        c = series[d].get((0, 0), 0)
        assert c % 2 == 0
        out.append(c // 2)
    return out


def mul_1d_series(a: list[int], b: list[int], max_deg: int) -> list[int]:
    res = [0] * (max_deg + 1)
    for i, va in enumerate(a):
        if va == 0:
            continue
        for j, vb in enumerate(b):
            if i + j <= max_deg:
                res[i + j] += va * vb
    return res


def inv_1_minus_t_pow(p: int, max_deg: int) -> list[int]:
    res = [0] * (max_deg + 1)
    for k in range(0, max_deg + 1, p):
        res[k] = 1
    return res


def coulomb_u1(nf: int, max_deg: int) -> list[int]:
    classical = inv_1_minus_t_pow(2, max_deg)
    res = [0] * (max_deg + 1)
    for m in range(-max_deg, max_deg + 1):
        deg = nf * abs(m)
        if deg <= max_deg:
            for j in range(max_deg + 1 - deg):
                res[deg + j] += classical[j]
    return res


def coulomb_u2(nf: int, max_deg: int) -> list[int]:
    p_eq = mul_1d_series(inv_1_minus_t_pow(2, max_deg), inv_1_minus_t_pow(4, max_deg), max_deg)
    p_neq = mul_1d_series(inv_1_minus_t_pow(2, max_deg), inv_1_minus_t_pow(2, max_deg), max_deg)
    res = [0] * (max_deg + 1)
    for m1 in range(-max_deg, max_deg + 1):
        for m2 in range(-max_deg, m1 + 1):
            deg = nf * (abs(m1) + abs(m2)) - 2 * (m1 - m2)
            if deg <= max_deg:
                p = p_eq if m1 == m2 else p_neq
                for j in range(max_deg + 1 - deg):
                    res[deg + j] += p[j]
    return res


def main() -> None:
    max_deg = 8

    # Vector 1: Finite-order truncation aliasing under exact_numeric_verifier
    h_u1_nf2 = higgs_u1(2, max_deg)
    h_prod = mul_1d_series(h_u1_nf2, h_u1_nf2, max_deg)
    h_su2_nf2 = higgs_su2(2, max_deg)
    assert h_prod[:4] == h_su2_nf2[:4]
    assert h_prod[4] != h_su2_nf2[4]

    # Vector 2: Observable / branch conflation (identical exact Higgs series, distinct Coulomb branches)
    h_u1_nf3 = higgs_u1(3, max_deg)
    h_u2_nf3 = higgs_u2(3, max_deg)
    c_u1_nf3 = coulomb_u1(3, max_deg)
    c_u2_nf3 = coulomb_u2(3, max_deg)
    assert h_u1_nf3 == h_u2_nf3
    assert c_u1_nf3 != c_u2_nf3

    # Vector 3: Bounded-rank false-positive (H_H == H_C holds for U(1)-[N] at N=2, fails at N=3)
    c_u1_nf2 = coulomb_u1(2, max_deg)
    assert h_u1_nf2 == c_u1_nf2
    assert h_u1_nf3 != c_u1_nf3

    print("=== FORM-21806 Spec Audit Quantitative Repro ===")
    print("1) Finite-truncation aliasing (exact Molien-Weyl coeffs t^0..t^8):")
    print(f"   U(1)_[2] x U(1)_[2] (dim_C=4): {h_prod}")
    print(f"   SU(2)_[2]           (dim_C=2): {h_su2_nf2}")
    print(f"   Exact match through t^3: {h_prod[:4]} == {h_su2_nf2[:4]}; diverges at t^4: {h_prod[4]} vs {h_su2_nf2[4]}")
    print("2) Observable/branch conflation (U(1)_[3] vs U(2)_[3], coeffs in t=z^(2*Delta)):")
    print(f"   Higgs   U(1)_[3] == U(2)_[3]: {h_u1_nf3} == {h_u2_nf3}")
    print(f"   Coulomb U(1)_[3] (dim_C=2):   {c_u1_nf3}")
    print(f"   Coulomb U(2)_[3] (dim_C=4):   {c_u2_nf3}")
    print(f"   Divergence at t^1: {c_u1_nf3[1]} vs {c_u2_nf3[1]} (plus free-hyper sector in ugly U(2)_[3])")
    print("3) Bounded-rank universal collapse (U(1)-[N] mirror self-duality H_H == H_C):")
    print(f"   N=2 exact diff (max |H_H - H_C|): {max(abs(a - b) for a, b in zip(h_u1_nf2, c_u1_nf2))}")
    print(f"   N=3 exact diff at t^2: {h_u1_nf3[2]} vs {c_u1_nf3[2]} (and t^3: {h_u1_nf3[3]} vs {c_u1_nf3[3]})")


if __name__ == "__main__":
    main()
