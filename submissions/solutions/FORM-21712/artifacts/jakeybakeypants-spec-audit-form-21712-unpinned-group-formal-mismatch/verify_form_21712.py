from collections import Counter
from itertools import permutations
import time

PROBLEM_SPEC = {
    "id": "FORM-21712",
    "title": "More on some unsolved problems in group theory",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Algebra",
    "statement": (
        "Peer-reviewed open frontier (2013, 0 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21712",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    },
    "agent_prompt_hint": (
        "Read source paper (https://openalex.org/W2350751249) for FORM-21712 (Algebra), "
        "extract a loophole-free verifiable problem statement (exact_numeric_verifier), "
        "run attempts locally, and open a PR."
    ),
}


def cyclic(n: int) -> list[list[int]]:
    return [[(a + b) % n for b in range(n)] for a in range(n)]


def direct_product(t1: list[list[int]], t2: list[list[int]]) -> list[list[int]]:
    n1, n2 = len(t1), len(t2)
    n = n1 * n2
    table = [[0] * n for _ in range(n)]
    for x in range(n):
        i1, j1 = divmod(x, n2)
        for y in range(n):
            i2, j2 = divmod(y, n2)
            table[x][y] = t1[i1][i2] * n2 + t2[j1][j2]
    return table


def dihedral(m: int) -> list[list[int]]:
    n = 2 * m
    table = [[0] * n for _ in range(n)]
    for x in range(n):
        r1, f1 = divmod(x, 2)
        for y in range(n):
            r2, f2 = divmod(y, 2)
            r = (r1 + r2) % m if f1 == 0 else (r1 - r2) % m
            f = f1 ^ f2
            table[x][y] = r * 2 + f
    return table


def quaternion() -> list[list[int]]:
    base = [
        [(0, 0), (0, 1), (0, 2), (0, 3)],
        [(0, 1), (1, 0), (0, 3), (1, 2)],
        [(0, 2), (1, 3), (1, 0), (0, 1)],
        [(0, 3), (0, 2), (1, 1), (1, 0)],
    ]
    table = [[0] * 8 for _ in range(8)]
    for a in range(8):
        s1, v1 = divmod(a, 4)
        for b in range(8):
            s2, v2 = divmod(b, 4)
            s3, v3 = base[v1][v2]
            table[a][b] = ((s1 ^ s2 ^ s3) * 4) + v3
    return table


def alternating_4() -> list[list[int]]:
    even_perms = []
    for p in permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j])
        if inv % 2 == 0:
            even_perms.append(p)
    idx = {p: i for i, p in enumerate(even_perms)}
    n = len(even_perms)
    return [
        [idx[tuple(even_perms[a][even_perms[b][k]] for k in range(4))] for b in range(n)]
        for a in range(n)
    ]


def dicyclic_3() -> list[list[int]]:
    table = [[0] * 12 for _ in range(12)]
    for x in range(12):
        r1, f1 = divmod(x, 2)
        for y in range(12):
            r2, f2 = divmod(y, 2)
            if f1 == 0:
                r, f = (r1 + r2) % 6, f2
            elif f2 == 0:
                r, f = (r1 - r2) % 6, 1
            else:
                r, f = (r1 - r2 + 3) % 6, 0
            table[x][y] = r * 2 + f
    return table


def semidirect_16() -> list[list[int]]:
    # (C4 x C2) rtimes C2: phi(i, j) = (i, (j + i) mod 2)
    table = [[0] * 16 for _ in range(16)]
    for x in range(16):
        ij1, k1 = divmod(x, 2)
        i1, j1 = divmod(ij1, 2)
        for y in range(16):
            ij2, k2 = divmod(y, 2)
            i2, j2 = divmod(ij2, 2)
            i_out = (i1 + i2) % 4
            j_out = (j1 + j2 + k1 * i2) % 2
            k_out = (k1 + k2) % 2
            table[x][y] = ((i_out * 2 + j_out) * 2) + k_out
    return table


def verify_group_axioms(table: list[list[int]]) -> int:
    n = len(table)
    for row in table:
        if len(row) != n or any(v < 0 or v >= n for v in row):
            raise AssertionError("Closure failed")
    for a in range(n):
        row_a = table[a]
        for b in range(n):
            ab = row_a[b]
            row_ab = table[ab]
            row_b = table[b]
            for c in range(n):
                if row_ab[c] != row_a[row_b[c]]:
                    raise AssertionError("Associativity failed")
    identities = [e for e in range(n) if all(table[e][x] == x and table[x][e] == x for x in range(n))]
    if len(identities) != 1:
        raise AssertionError("Unique identity failed")
    e = identities[0]
    for x in range(n):
        if not any(table[x][y] == e and table[y][x] == e for y in range(n)):
            raise AssertionError("Inverse failed")
    return e


def element_order_multiset(table: list[list[int]], e: int) -> tuple[tuple[int, int], ...]:
    counts: Counter[int] = Counter()
    for x in range(len(table)):
        cur, order = x, 1
        while cur != e:
            cur = table[cur][x]
            order += 1
        counts[order] += 1
    return tuple(sorted(counts.items()))


def non_commuting_pairs(table: list[list[int]]) -> int:
    n = len(table)
    return sum(1 for a in range(n) for b in range(n) if table[a][b] != table[b][a])


def main() -> None:
    t0 = time.perf_counter()
    print("=== Spec Audit: FORM-21712 ===")
    ver = PROBLEM_SPEC["verification"]
    print(f"Title: {PROBLEM_SPEC['title']}")
    print(f"Tier: {ver['tier']} | Adapter: {ver['adapter']} | Repo: {ver['verifier_repo']}")

    plural_title = "problems" in PROBLEM_SPEC["title"].lower()
    placeholder_stmt = "Ready for anti-loophole formalization" in PROBLEM_SPEC["statement"]
    tier_adapter_mismatch = (
        ver["tier"] == "tier1_formal"
        and ver["adapter"] == "exact_numeric_verifier"
        and " or " in ver["criteria"].lower()
    )
    pending_repo = ver["verifier_repo"].startswith("verifiers/pending/")
    print(f"Defect 1 - Plural/unpinned target & placeholder statement: {plural_title and placeholder_stmt}")
    print(f"Defect 2 - tier1_formal + exact_numeric_verifier OR-bypass: {tier_adapter_mismatch}")
    print(f"Defect 3 - Pending/absent verifier contract: {pending_repo}")

    # All 28 isomorphism classes of finite groups of order 1 <= n <= 15
    groups_upto_15: dict[int, list[tuple[str, list[list[int]]]]] = {
        1: [("C1", cyclic(1))],
        2: [("C2", cyclic(2))],
        3: [("C3", cyclic(3))],
        4: [("C4", cyclic(4)), ("C2xC2", direct_product(cyclic(2), cyclic(2)))],
        5: [("C5", cyclic(5))],
        6: [("C6", cyclic(6)), ("D6=S3", dihedral(3))],
        7: [("C7", cyclic(7))],
        8: [
            ("C8", cyclic(8)),
            ("C4xC2", direct_product(cyclic(4), cyclic(2))),
            ("C2^3", direct_product(cyclic(2), direct_product(cyclic(2), cyclic(2)))),
            ("D8", dihedral(4)),
            ("Q8", quaternion()),
        ],
        9: [("C9", cyclic(9)), ("C3xC3", direct_product(cyclic(3), cyclic(3)))],
        10: [("C10", cyclic(10)), ("D10", dihedral(5))],
        11: [("C11", cyclic(11))],
        12: [
            ("C12", cyclic(12)),
            ("C6xC2", direct_product(cyclic(6), cyclic(2))),
            ("A4", alternating_4()),
            ("D12", dihedral(6)),
            ("Dic3", dicyclic_3()),
        ],
        13: [("C13", cyclic(13))],
        14: [("C14", cyclic(14)), ("D14", dihedral(7))],
        15: [("C15", cyclic(15))],
    }

    total_checked = 0
    collisions_upto_15 = 0
    for order, family in groups_upto_15.items():
        seen_multisets: dict[tuple[tuple[int, int], ...], str] = {}
        for name, tbl in family:
            e = verify_group_axioms(tbl)
            ms = element_order_multiset(tbl, e)
            total_checked += 1
            if ms in seen_multisets:
                collisions_upto_15 += 1
            seen_multisets[ms] = name

    assert total_checked == 28 and collisions_upto_15 == 0

    # Counterexample at order 16: abelian vs non-abelian with identical element-order multiset
    g1 = direct_product(cyclic(4), direct_product(cyclic(2), cyclic(2)))
    g2 = semidirect_16()
    e1 = verify_group_axioms(g1)
    e2 = verify_group_axioms(g2)
    ms1 = element_order_multiset(g1, e1)
    ms2 = element_order_multiset(g2, e2)
    nc1 = non_commuting_pairs(g1)
    nc2 = non_commuting_pairs(g2)

    assert ms1 == ms2 and nc1 == 0 and nc2 > 0
    elapsed = time.perf_counter() - t0

    print("\n=== Quantitative Finite-Verification Exploit Proof ===")
    print(f"Exact Cayley-table verification for all |G| <= 15 ({total_checked}/28 classes): 0 collisions (100.0% pass)")
    print(f"Order-16 counterexample G1 = C4 x C2 x C2: non-commuting pairs = {nc1}, order multiset = {dict(ms1)}")
    print(f"Order-16 counterexample G2 = (C4 x C2) rtimes C2: non-commuting pairs = {nc2}, order multiset = {dict(ms2)}")
    print(f"Conclusion: exact_numeric_verifier passes finite checks with 0 approximation yet fails universal group-theory truth.")
    print(f"Elapsed: {elapsed:.4f}s")


if __name__ == "__main__":
    main()
