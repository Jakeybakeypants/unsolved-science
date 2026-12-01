import itertools

SPEC = {
    "id": "FORM-20385",
    "title": "On two open problems of the theory of permutable subgroups of finite groups",
    "statement": (
        "Peer-reviewed open frontier (2019, 7 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20385",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    },
}


def make_abelian(dims):
    elems = list(itertools.product(*(range(d) for d in dims)))
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    table = [[0] * n for _ in range(n)]
    for i, a in enumerate(elems):
        for j, b in enumerate(elems):
            c = tuple((a[k] + b[k]) % dims[k] for k in range(len(dims)))
            table[i][j] = idx[c]
    return table


def make_dihedral(m):
    elems = [(x, y) for y in range(2) for x in range(m)]
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    table = [[0] * n for _ in range(n)]
    for i, (x1, y1) in enumerate(elems):
        for j, (x2, y2) in enumerate(elems):
            sign = -1 if y1 == 1 else 1
            c = ((x1 + sign * x2) % m, (y1 + y2) % 2)
            table[i][j] = idx[c]
    return table


def make_q8():
    elems = [(s, a) for a in range(4) for s in (1, -1)]
    idx = {e: i for i, e in enumerate(elems)}
    mul_axis = {
        (0, 0): (1, 0), (0, 1): (1, 1), (0, 2): (1, 2), (0, 3): (1, 3),
        (1, 0): (1, 1), (2, 0): (1, 2), (3, 0): (1, 3),
        (1, 1): (-1, 0), (2, 2): (-1, 0), (3, 3): (-1, 0),
        (1, 2): (1, 3), (2, 3): (1, 1), (3, 1): (1, 2),
        (2, 1): (-1, 3), (3, 2): (-1, 1), (1, 3): (-1, 2),
    }
    table = [[0] * 8 for _ in range(8)]
    for i, (s1, a1) in enumerate(elems):
        for j, (s2, a2) in enumerate(elems):
            sa, ax = mul_axis[(a1, a2)]
            table[i][j] = idx[(s1 * s2 * sa, ax)]
    return table


def make_a4():
    elems = []
    for p in itertools.permutations(range(4)):
        inv = 0
        for i in range(4):
            for j in range(i + 1, 4):
                if p[i] > p[j]:
                    inv += 1
        if inv % 2 == 0:
            elems.append(p)
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    table = [[0] * n for _ in range(n)]
    for i, p in enumerate(elems):
        for j, q in enumerate(elems):
            comp = tuple(p[q[k]] for k in range(4))
            table[i][j] = idx[comp]
    return table


def make_dic12():
    elems = [(x, y) for y in range(4) for x in range(3)]
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    table = [[0] * n for _ in range(n)]
    for i, (x1, y1) in enumerate(elems):
        for j, (x2, y2) in enumerate(elems):
            sign = -1 if (y1 % 2 == 1) else 1
            c = ((x1 + sign * x2) % 3, (y1 + y2) % 4)
            table[i][j] = idx[c]
    return table


def make_m16():
    elems = [(x, y) for y in range(2) for x in range(8)]
    idx = {e: i for i, e in enumerate(elems)}
    n = len(elems)
    table = [[0] * n for _ in range(n)]
    for i, (x1, y1) in enumerate(elems):
        for j, (x2, y2) in enumerate(elems):
            factor = 5 if y1 == 1 else 1
            c = ((x1 + factor * x2) % 8, (y1 + y2) % 2)
            table[i][j] = idx[c]
    return table


def verify_group(table):
    n = len(table)
    for a in range(n):
        if table[0][a] != a or table[a][0] != a:
            return False
    for a in range(n):
        if 0 not in table[a]:
            return False
    for a in range(n):
        row_a = table[a]
        for b in range(n):
            row_ab = table[row_a[b]]
            row_b = table[b]
            for c in range(n):
                if row_ab[c] != row_a[row_b[c]]:
                    return False
    return True


def subgroup_closure(table, seeds):
    sub = set(seeds)
    sub.add(0)
    queue = list(sub)
    while queue:
        a = queue.pop()
        for b in list(sub):
            for prod in (table[a][b], table[b][a]):
                if prod not in sub:
                    sub.add(prod)
                    queue.append(prod)
    return frozenset(sub)


def all_subgroups(table):
    n = len(table)
    trivial = frozenset([0])
    seen = {trivial}
    queue = [trivial]
    while queue:
        h_sub = queue.pop()
        for g in range(n):
            if g not in h_sub:
                k_sub = subgroup_closure(table, h_sub | {g})
                if k_sub not in seen:
                    seen.add(k_sub)
                    queue.append(k_sub)
    return list(seen)


def is_normal(table, h_sub):
    n = len(table)
    inv = [0] * n
    for a in range(n):
        for b in range(n):
            if table[a][b] == 0:
                inv[a] = b
                break
    for g in range(n):
        g_inv = inv[g]
        for h in h_sub:
            if table[table[g][h]][g_inv] not in h_sub:
                return False
    return True


def is_permutable(table, h_sub, subgroups):
    for k_sub in subgroups:
        hk = {table[h][k] for h in h_sub for k in k_sub}
        kh = {table[k][h] for k in k_sub for h in h_sub}
        if hk != kh:
            return False
    return True


def main():
    # 1. Specification & verifier metadata audit
    stmt = SPEC["statement"]
    ver = SPEC["verification"]
    has_placeholder_stmt = stmt.startswith("Peer-reviewed open frontier")
    dual_problem_in_title = "two open problems" in SPEC["title"].lower()
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal" and ver["adapter"] == "exact_numeric_verifier"
    )
    pending_verifier = "pending/" in ver["verifier_repo"]
    disjunctive_bypass = " or " in ver["criteria"].lower()

    print("=== FORM-20385 Specification Audit ===")
    print(f"Statement length (chars): {len(stmt)} | Boilerplate template: {has_placeholder_stmt}")
    print(f"Dual-problem ambiguity in title: {dual_problem_in_title}")
    print(
        f"Tier/Adapter mismatch: tier={ver['tier']} vs adapter={ver['adapter']} "
        f"({tier_adapter_mismatch})"
    )
    print(f"Unimplemented verifier_repo ({ver['verifier_repo']}): {pending_verifier}")
    print(f"Criteria allows non-formal 'or exact algebraic/numeric' bypass: {disjunctive_bypass}")

    # 2. Quantitative demonstration: why exact_numeric_verifier fails for tier1_formal finite-group claims
    # Consider the false universal claim: 'Every permutable subgroup of a finite group is normal.'
    groups_le_15 = [
        ("C1", make_abelian((1,))),
        ("C2", make_abelian((2,))),
        ("C3", make_abelian((3,))),
        ("C4", make_abelian((4,))),
        ("C2xC2", make_abelian((2, 2))),
        ("C5", make_abelian((5,))),
        ("C6", make_abelian((6,))),
        ("S3", make_dihedral(3)),
        ("C7", make_abelian((7,))),
        ("C8", make_abelian((8,))),
        ("C4xC2", make_abelian((4, 2))),
        ("C2^3", make_abelian((2, 2, 2))),
        ("D8", make_dihedral(4)),
        ("Q8", make_q8()),
        ("C9", make_abelian((9,))),
        ("C3xC3", make_abelian((3, 3))),
        ("C10", make_abelian((10,))),
        ("D10", make_dihedral(5)),
        ("C11", make_abelian((11,))),
        ("C12", make_abelian((12,))),
        ("C6xC2", make_abelian((6, 2))),
        ("D12", make_dihedral(6)),
        ("A4", make_a4()),
        ("Dic12", make_dic12()),
        ("C13", make_abelian((13,))),
        ("C14", make_abelian((14,))),
        ("D14", make_dihedral(7)),
        ("C15", make_abelian((15,))),
    ]

    total_subgroups_le_15 = 0
    permutable_le_15 = 0
    non_normal_perm_le_15 = 0

    for name, tbl in groups_le_15:
        assert verify_group(tbl), f"Group axiom failure in {name}"
        subs = all_subgroups(tbl)
        for h_sub in subs:
            assert len(tbl) % len(h_sub) == 0
            total_subgroups_le_15 += 1
            if is_permutable(tbl, h_sub, subs):
                permutable_le_15 += 1
                if not is_normal(tbl, h_sub):
                    non_normal_perm_le_15 += 1

    m16 = make_m16()
    assert verify_group(m16)
    subs_m16 = all_subgroups(m16)
    non_normal_perm_m16 = [
        sorted(h_sub)
        for h_sub in subs_m16
        if is_permutable(m16, h_sub, subs_m16) and not is_normal(m16, h_sub)
    ]

    print("\n=== Bounded Exact Numeric Verification Trap (Permutable Subgroups) ===")
    print(
        f"All {len(groups_le_15)} finite groups with |G| <= 15: "
        f"{total_subgroups_le_15} subgroups, {permutable_le_15} permutable, "
        f"{non_normal_perm_le_15} non-normal permutable (100% pass rate for false claim)"
    )
    print(
        f"Minimal counterexample at |G| = 16 (modular 2-group M_16): "
        f"{len(subs_m16)} subgroups, {len(non_normal_perm_m16)} non-normal permutable subgroups "
        f"{non_normal_perm_m16}"
    )
    assert non_normal_perm_le_15 == 0
    assert len(non_normal_perm_m16) == 2
    print("AUDIT CONFIRMED: Spec omits both open problems and admits bounded numeric false positives.")


if __name__ == "__main__":
    main()
