from fractions import Fraction


def rref_nullity(matrix, num_cols):
    """Exact Gaussian elimination over Q to compute nullity of matrix."""
    rows = [list(r) for r in matrix]
    m = len(rows)
    pivot_row = 0
    rank = 0
    for col in range(num_cols):
        if pivot_row >= m:
            break
        sel = None
        for r in range(pivot_row, m):
            if rows[r][col] != 0:
                sel = r
                break
        if sel is None:
            continue
        rows[pivot_row], rows[sel] = rows[sel], rows[pivot_row]
        piv = rows[pivot_row][col]
        rows[pivot_row] = [v / piv for v in rows[pivot_row]]
        for r in range(m):
            if r != pivot_row and rows[r][col] != 0:
                factor = rows[r][col]
                rows[r] = [rows[r][c] - factor * rows[pivot_row][c] for c in range(num_cols)]
        pivot_row += 1
        rank += 1
    return num_cols - rank


def gen_monomials(var_degs, relations, max_deg):
    """Generate basis monomials up to max_deg modulo a monomial ideal."""
    n = len(var_degs)
    basis = {d: [] for d in range(max_deg + 1)}

    def divisible(exp, rel):
        return all(exp[i] >= rel[i] for i in range(n))

    def dfs(idx, cur_exp, cur_deg):
        if any(divisible(cur_exp, rel) for rel in relations):
            return
        if idx == n:
            basis[cur_deg].append(tuple(cur_exp))
            return
        d = var_degs[idx]
        k = 0
        while cur_deg + k * d <= max_deg:
            cur_exp[idx] = k
            dfs(idx + 1, cur_exp, cur_deg + k * d)
            k += 1
        cur_exp[idx] = 0

    dfs(0, [0] * n, 0)
    return basis


def neg_derivation_dims(var_degs, relations):
    """Exact dim Der_{<0}(Q[x_1, x_n]/I) for even-degree graded algebras."""
    max_deg = max(sum(rel[i] * var_degs[i] for i in range(len(var_degs))) for rel in relations)
    basis = gen_monomials(var_degs, relations, max_deg)
    n = len(var_degs)
    total_dim = 0
    by_deg = {}

    def is_zero(exp):
        return any(all(exp[i] >= rel[i] for i in range(n)) for rel in relations)

    for k in range(1, max_deg + 1):
        unknowns = []
        unk_idx = {}
        for i in range(n):
            target_deg = var_degs[i] - k
            if target_deg >= 0:
                for b in basis[target_deg]:
                    unk_idx[(i, b)] = len(unknowns)
                    unknowns.append((i, b))
        if not unknowns:
            continue
        eq_rows = []
        for rel in relations:
            rel_deg = sum(rel[i] * var_degs[i] for i in range(n))
            out_deg = rel_deg - k
            if out_deg < 0:
                continue
            out_basis = basis[out_deg]
            out_pos = {m: j for j, m in enumerate(out_basis)}
            block = [[Fraction(0) for _ in range(len(unknowns))] for _ in range(len(out_basis))]
            for i in range(n):
                if rel[i] == 0:
                    continue
                rem = list(rel)
                rem[i] -= 1
                target_deg = var_degs[i] - k
                if target_deg < 0:
                    continue
                for b in basis[target_deg]:
                    prod = tuple(rem[t] + b[t] for t in range(n))
                    if not is_zero(prod):
                        block[out_pos[prod]][unk_idx[(i, b)]] += Fraction(rel[i])
            eq_rows.extend(block)
        nullity = rref_nullity(eq_rows, len(unknowns))
        if nullity > 0:
            by_deg[-k] = nullity
            total_dim += nullity
    return total_dim, by_deg


def mul_sullivan(a, b, degs):
    """Multiply two elements in graded-commutative algebra Lambda(u,x,y,z3,z5,z7)."""
    # Generators ordered: 0:u(3), 1:x(2), 2:y(4), 3:z3(3), 4:z5(5), 5:z7(7)
    odd_indices = [0, 3, 4, 5]
    out = {}
    for m1, c1 in a.items():
        for m2, c2 in b.items():
            sign = 1
            merged = list(m1)
            skip = False
            for idx in range(len(degs)):
                if m2[idx] == 0:
                    continue
                if idx in odd_indices and merged[idx] > 0:
                    skip = True
                    break
                if idx in odd_indices:
                    swaps = sum(merged[j] for j in odd_indices if j > idx)
                    if swaps % 2 == 1:
                        sign = -sign
                merged[idx] += m2[idx]
            if not skip:
                key = tuple(merged)
                val = out.get(key, Fraction(0)) + sign * c1 * c2
                if val != 0:
                    out[key] = val
                elif key in out:
                    del out[key]
    return out


def diff_sullivan(elem, degs, gen_diffs):
    """Apply graded derivation D of degree +1 on Lambda(u,x,y,z3,z5,z7)."""
    out = {}
    for mon, coeff in elem.items():
        parity_prefix = 0
        for idx, power in enumerate(mon):
            if power == 0:
                continue
            # D(g^p) = p * g^(p-1) * D(g) for even g, or D(g) for p=1 odd g
            reduced = list(mon)
            reduced[idx] -= 1
            term_left = {tuple(reduced): coeff * power * (-1 if parity_prefix % 2 == 1 else 1)}
            term_prod = mul_sullivan(term_left, gen_diffs[idx], degs)
            for k, v in term_prod.items():
                nv = out.get(k, Fraction(0)) + v
                if nv != 0:
                    out[k] = nv
                elif k in out:
                    del out[k]
            parity_prefix += (power * degs[idx]) % 2
    return out


def main():
    print("=== MATH-10478 Spec Audit Quantitative Repro ===\n")

    # 1. Exact counterexamples showing 'certain fibrations' is unidentifiable
    # Case A: Hopf fibration S^3 -> S^7 -> S^4 (elliptic fiber, chi(S^3) = 0)
    # E_2 basis: {1, x, u, u*x}, d_4(x) = u
    d4 = [
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(1), Fraction(0), Fraction(0)],
        [Fraction(0), Fraction(0), Fraction(0), Fraction(0)],
    ]
    rank_d4 = 4 - rref_nullity(d4, 4)
    dim_e2_hopf = 4
    dim_einf_hopf = dim_e2_hopf - 2 * rank_d4
    print(f"[1a] S^3 -> S^7 -> S^4 (elliptic, chi=0): dim(E_2)={dim_e2_hopf}, rank(d_4)={rank_d4}, dim(E_inf)={dim_einf_hopf} (NON-COLLAPSE)")
    assert dim_einf_hopf < dim_e2_hopf

    # Case B: Fibration (S^2 v S^4) -> E -> S^3
    # Fiber has purely even cohomology H*(S^2 v S^4; Q) and chi = 3 > 0, but is non-elliptic.
    degs = [3, 2, 4, 3, 5, 7]  # u, x, y, z3, z5, z7
    g = lambda idx: {(1 if i == idx else 0 for i in range(6)): Fraction(1)}
    m_vec = lambda *pairs: {tuple(dict(pairs).get(i, 0) for i in range(6)): Fraction(1)}
    u_g = m_vec((0, 1))
    x_g = m_vec((1, 1))
    y_g = m_vec((2, 1))
    z3_g = m_vec((3, 1))
    z5_g = m_vec((4, 1))
    gen_diffs = [
        {},  # D(u) = 0
        {},  # D(x) = 0
        mul_sullivan(u_g, x_g, degs),  # D(y) = u*x
        mul_sullivan(x_g, x_g, degs),  # D(z3) = x^2
        {**mul_sullivan(x_g, y_g, degs), **mul_sullivan(u_g, z3_g, degs)},  # D(z5) = x*y + u*z3
        {
            **mul_sullivan(y_g, y_g, degs),
            **{k: 2 * v for k, v in mul_sullivan(u_g, z5_g, degs).items()},
        },  # D(z7) = y^2 + 2*u*z5
    ]
    for idx, name in enumerate(["u", "x", "y", "z3", "z5", "z7"]):
        d2 = diff_sullivan(gen_diffs[idx], degs, gen_diffs)
        assert d2 == {}, f"D^2({name}) != 0: {d2}"
    # E_2 basis for H*(S^3) tensor H*(S^2 v S^4): {1, x, y, u, u*x, u*y}, d_3(y) = u*x
    d3 = [[Fraction(0) for _ in range(6)] for _ in range(6)]
    d3[4][2] = Fraction(1)
    rank_d3 = 6 - rref_nullity(d3, 6)
    dim_e2_wedge = 6
    dim_einf_wedge = dim_e2_wedge - 2 * rank_d3
    print(
        f"[1b] (S^2 v S^4) -> E -> S^3 (even H*, chi=3, non-elliptic): "
        f"D^2=0 verified, dim(E_2)={dim_e2_wedge}, rank(d_3)={rank_d3}, dim(E_inf)={dim_einf_wedge} (NON-COLLAPSE)"
    )
    assert dim_einf_wedge < dim_e2_wedge

    # Exact negative-degree derivation check on H*(S^2 v S^4; Q)
    dim_der_wedge, by_deg_wedge = neg_derivation_dims([2, 4], [(2, 0), (1, 1), (0, 2)])
    print(f"[1c] dim Der_{{<0}}(H*(S^2 v S^4; Q)) = {dim_der_wedge} (by degree: {by_deg_wedge})")
    assert dim_der_wedge == 1

    # 2. Reward-hacking exact_numeric_verifier on finite F_0-spaces
    print("\n[2] Demonstrating exact_numeric_verifier loophole on finite F_0-spaces:")
    f0_cases = [
        ("CP^2", [2], [(3,)]),  # Q[x]/(x^3)
        ("CP^3", [2], [(4,)]),  # Q[x]/(x^4)
        ("S^2 x S^2", [2, 2], [(2, 0), (0, 2)]),  # Q[x,y]/(x^2, y^2)
        ("CP^2 x CP^2", [2, 2], [(3, 0), (0, 3)]),  # Q[x,y]/(x^3, y^3)
        ("CP^2 x S^4", [2, 4], [(3, 0), (0, 2)]),  # Q[x,y]/(x^3, y^2)
    ]
    for label, vdegs, rels in f0_cases:
        tdim, bdeg = neg_derivation_dims(vdegs, rels)
        assert tdim == 0
        print(f"    - {label:12s}: exact Q-rank proof Der_{{<0}}(H*) = {tdim} => E_2 = E_inf for all fibrations")
    print("    => Satisfies 'exact algebraic/numeric verification with zero approximation' without proving the universal conjecture!")


if __name__ == "__main__":
    main()
