"""Quantitative spec-audit reproducer for FORM-20704.

Demonstrates two concrete verification loopholes in FORM-20704:
1. Tier-1 formal vs exact_numeric_verifier OR-bypass: bounded zero-approximation
   verification passes 100% of orders n < 60 as solvable, then fails at n = 60 (A_5).
2. Unspecified algebraic invariant conflation: exact zero-approximation integer
   invariants fail to separate non-isomorphic groups (D_8 vs Q_8 at order 8 have
   identical 5x5 character tables; C_8 x C_2 vs M_16 at order 16 have identical
   element-order spectra).
"""

from itertools import permutations
import math


def verify_group_axioms(table):
    n = len(table)
    for i in range(n):
        for j in range(n):
            val = table[i][j]
            if not (0 <= val < n):
                return False, None
    identities = [
        e for e in range(n)
        if all(table[e][x] == x and table[x][e] == x for x in range(n))
    ]
    if len(identities) != 1:
        return False, None
    e = identities[0]
    for i in range(n):
        for j in range(n):
            ij = table[i][j]
            for k in range(n):
                if table[ij][k] != table[i][table[j][k]]:
                    return False, None
    for x in range(n):
        invs = [y for y in range(n) if table[x][y] == e and table[y][x] == e]
        if len(invs) != 1:
            return False, None
    return True, e


def compute_inverses(table, e):
    n = len(table)
    inv = [0] * n
    for x in range(n):
        for y in range(n):
            if table[x][y] == e:
                inv[x] = y
                break
    return inv


def element_order_spectrum(table, e):
    n = len(table)
    spectrum = {}
    for x in range(n):
        cur = x
        order = 1
        while cur != e:
            cur = table[cur][x]
            order += 1
        spectrum[order] = spectrum.get(order, 0) + 1
    return dict(sorted(spectrum.items()))


def conjugacy_classes(table, inv):
    n = len(table)
    seen = set()
    classes = []
    for x in range(n):
        if x in seen:
            continue
        cls = frozenset(table[table[g][x]][inv[g]] for g in range(n))
        seen.update(cls)
        classes.append(cls)
    classes.sort(key=len)
    return classes


def commutator_subgroup(table, inv):
    n = len(table)
    gens = set()
    for g in range(n):
        for h in range(n):
            comm = table[table[table[g][h]][inv[g]]][inv[h]]
            gens.add(comm)
    sub = set(gens)
    frontier = list(gens)
    while frontier:
        nxt = []
        for a in frontier:
            for b in list(sub):
                for prod in (table[a][b], table[b][a]):
                    if prod not in sub:
                        sub.add(prod)
                        nxt.append(prod)
        frontier = nxt
    return sub


def derived_series_terminates(table, e, inv):
    sub = set(range(len(table)))
    steps = 0
    while len(sub) > 1:
        gens = set()
        sub_list = list(sub)
        for g in sub_list:
            for h in sub_list:
                gens.add(table[table[table[g][h]][inv[g]]][inv[h]])
        nxt_sub = set(gens)
        frontier = list(gens)
        while frontier:
            nxt = []
            for a in frontier:
                for b in list(nxt_sub):
                    for prod in (table[a][b], table[b][a]):
                        if prod not in nxt_sub:
                            nxt_sub.add(prod)
                            nxt.append(prod)
            frontier = nxt
        if nxt_sub == sub:
            return False, steps, len(sub)
        sub = nxt_sub
        steps += 1
    return True, steps, 1


def build_d8():
    table = [[0] * 8 for _ in range(8)]
    for i1 in range(4):
        for j1 in range(2):
            u = 2 * i1 + j1
            sign = 1 if j1 == 0 else -1
            for i2 in range(4):
                for j2 in range(2):
                    v = 2 * i2 + j2
                    i3 = (i1 + sign * i2) % 4
                    j3 = (j1 + j2) % 2
                    table[u][v] = 2 * i3 + j3
    return table


def build_q8():
    elems = [(s, a) for a in range(4) for s in (1, -1)]
    idx = {el: k for k, el in enumerate(elems)}
    table = [[0] * 8 for _ in range(8)]
    for u, (s1, a1) in enumerate(elems):
        for v, (s2, a2) in enumerate(elems):
            if a1 == 0:
                res = (s1 * s2, a2)
            elif a2 == 0:
                res = (s1 * s2, a1)
            elif a1 == a2:
                res = (-s1 * s2, 0)
            elif (a1 % 3) + 1 == a2:
                res = (s1 * s2, 6 - a1 - a2)
            else:
                res = (-s1 * s2, 6 - a1 - a2)
            table[u][v] = idx[res]
    return table


def build_c8_x_c2():
    table = [[0] * 16 for _ in range(16)]
    for i1 in range(8):
        for j1 in range(2):
            for i2 in range(8):
                for j2 in range(2):
                    table[2 * i1 + j1][2 * i2 + j2] = 2 * ((i1 + i2) % 8) + ((j1 + j2) % 2)
    return table


def build_m16():
    table = [[0] * 16 for _ in range(16)]
    for i1 in range(8):
        for j1 in range(2):
            mult = 1 if j1 == 0 else 5
            for i2 in range(8):
                for j2 in range(2):
                    table[2 * i1 + j1][2 * i2 + j2] = 2 * ((i1 + mult * i2) % 8) + ((j1 + j2) % 2)
    return table


def build_dihedral(m):
    n = 2 * m
    table = [[0] * n for _ in range(n)]
    for i1 in range(m):
        for j1 in range(2):
            sign = 1 if j1 == 0 else -1
            for i2 in range(m):
                for j2 in range(2):
                    table[2 * i1 + j1][2 * i2 + j2] = 2 * ((i1 + sign * i2) % m) + ((j1 + j2) % 2)
    return table


def build_a5():
    evens = []
    for p in permutations(range(5)):
        inv_cnt = 0
        for i in range(5):
            for j in range(i + 1, 5):
                if p[i] > p[j]:
                    inv_cnt += 1
        if inv_cnt % 2 == 0:
            evens.append(p)
    idx = {p: k for k, p in enumerate(evens)}
    n = len(evens)
    table = [[0] * n for _ in range(n)]
    for u, p in enumerate(evens):
        for v, q in enumerate(evens):
            comp = tuple(p[q[i]] for i in range(5))
            table[u][v] = idx[comp]
    return table


def verify_char_table_orthogonality(class_sizes, char_table, order):
    k = len(class_sizes)
    for a in range(k):
        for b in range(k):
            dot = sum(class_sizes[c] * char_table[a][c] * char_table[b][c] for c in range(k))
            expected = order if a == b else 0
            if dot != expected:
                return False
    return True


def main():
    print("=== FORM-20704 Spec Audit Reproducer ===")
    print("Check 1: Exact algebraic invariant conflation (zero approximation)")

    d8 = build_d8()
    q8 = build_q8()
    ok_d8, e_d8 = verify_group_axioms(d8)
    ok_q8, e_q8 = verify_group_axioms(q8)
    assert ok_d8 and ok_q8
    inv_d8 = compute_inverses(d8, e_d8)
    inv_q8 = compute_inverses(q8, e_q8)
    cls_d8 = [len(c) for c in conjugacy_classes(d8, inv_d8)]
    cls_q8 = [len(c) for c in conjugacy_classes(q8, inv_q8)]
    spec_d8 = element_order_spectrum(d8, e_d8)
    spec_q8 = element_order_spectrum(q8, e_q8)

    shared_char_table = [
        [1, 1, 1, 1, 1],
        [1, 1, 1, -1, -1],
        [1, 1, -1, 1, -1],
        [1, 1, -1, -1, 1],
        [2, -2, 0, 0, 0],
    ]
    ortho_d8 = verify_char_table_orthogonality(cls_d8, shared_char_table, 8)
    ortho_q8 = verify_char_table_orthogonality(cls_q8, shared_char_table, 8)
    assert cls_d8 == cls_q8 == [1, 1, 2, 2, 2]
    assert ortho_d8 and ortho_q8
    assert spec_d8[2] != spec_q8[2]

    print(f"  Order 8 D_8 vs Q_8: class_sizes={cls_d8}, char_table_orthogonal=True, "
          f"order_2_elements=({spec_d8[2]} vs {spec_q8[2]}) -> NON-ISOMORPHIC")

    c8c2 = build_c8_x_c2()
    m16 = build_m16()
    ok_c, e_c = verify_group_axioms(c8c2)
    ok_m, e_m = verify_group_axioms(m16)
    assert ok_c and ok_m
    inv_c = compute_inverses(c8c2, e_c)
    inv_m = compute_inverses(m16, e_m)
    spec_c = element_order_spectrum(c8c2, e_c)
    spec_m = element_order_spectrum(m16, e_m)
    comm_c = commutator_subgroup(c8c2, inv_c)
    comm_m = commutator_subgroup(m16, inv_m)
    assert spec_c == spec_m == {1: 1, 2: 3, 4: 4, 8: 8}
    assert len(comm_c) == 1 and len(comm_m) == 2

    print(f"  Order 16 C_8xC_2 vs M_16: exact order_spectrum={spec_c} (100% match), "
          f"|[G,G]|=({len(comm_c)} vs {len(comm_m)}) -> ABELIAN vs NON-ABELIAN")

    print("Check 2: Bounded exact_numeric_verifier bypass vs Tier-1 formal universality")
    dihedral_solvable = 0
    dihedral_total = 0
    for m in range(2, 30):
        dm = build_dihedral(m)
        ok_dm, e_dm = verify_group_axioms(dm)
        assert ok_dm
        inv_dm = compute_inverses(dm, e_dm)
        solv, _, _ = derived_series_terminates(dm, e_dm, inv_dm)
        dihedral_total += 1
        if solv:
            dihedral_solvable += 1
    assert dihedral_solvable == dihedral_total == 28

    a5 = build_a5()
    ok_a5, e_a5 = verify_group_axioms(a5)
    assert ok_a5 and len(a5) == 60
    inv_a5 = compute_inverses(a5, e_a5)
    solv_a5, _, fixed_size = derived_series_terminates(a5, e_a5, inv_a5)
    cls_a5 = [len(c) for c in conjugacy_classes(a5, inv_a5)]
    normal_divisors = []
    for mask in range(1, 1 << len(cls_a5)):
        s = sum(cls_a5[i] for i in range(len(cls_a5)) if (mask >> i) & 1)
        if (mask & 1) and (60 % s == 0):
            normal_divisors.append(s)
    assert not solv_a5 and fixed_size == 60 and normal_divisors == [1, 60]

    print(f"  Bounded exact check (D_2m for 4 <= |G| <= 58): {dihedral_solvable}/{dihedral_total} (100.0%) solvable")
    print(f"  Counterexample at |G|=60 (A_5): solvable={solv_a5}, |[A_5,A_5]|={fixed_size}, "
          f"class_sizes={cls_a5}, valid_normal_subgroup_orders={normal_divisors}")
    print("CONCLUSION: Spec admits unidentifiable exact checks and bounded-order bypasses.")


if __name__ == "__main__":
    main()
