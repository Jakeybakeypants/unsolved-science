import itertools
import json

SPEC = {
    "id": "FORM-20950",
    "title": "On an open problem about $$\\sigma $$-wideness of subgroups",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Algebra",
    "statement": (
        "Peer-reviewed open frontier (2026, 0 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20950",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def invert(p):
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return tuple(inv)


def generate_group(degree, gens):
    e = tuple(range(degree))
    seen = {e}
    queue = [e]
    all_gens = list(gens) + [invert(g) for g in gens]
    idx = 0
    while idx < len(queue):
        cur = queue[idx]
        idx += 1
        for g in all_gens:
            nxt = compose(cur, g)
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return e, frozenset(seen)


def cyclic_gen(n):
    return tuple((i + 1) % n for i in range(n))


def direct_product_gens(n1, n2):
    g1 = tuple((i + 1) % n1 for i in range(n1)) + tuple(range(n1, n1 + n2))
    g2 = tuple(range(n1)) + tuple(n1 + (j + 1) % n2 for j in range(n2))
    return [g1, g2]


def direct_product_3_gens(n1, n2, n3):
    total = n1 + n2 + n3
    g1 = tuple((i + 1) % n1 for i in range(n1)) + tuple(range(n1, total))
    g2 = (
        tuple(range(n1))
        + tuple(n1 + (j + 1) % n2 for j in range(n1, n1 + n2))
        + tuple(range(n1 + n2, total))
    )
    g3 = tuple(range(n1 + n2)) + tuple(n1 + n2 + (k + 1) % n3 for k in range(n3))
    return [g1, g2, g3]


def dihedral_gens(n):
    r = tuple((i + 1) % n for i in range(n))
    s = tuple((n - i) % n for i in range(n))
    return [r, s]


def build_catalog():
    q8_i = (2, 3, 1, 0, 6, 7, 5, 4)
    q8_j = (4, 5, 7, 6, 1, 0, 2, 3)
    a4_g1 = (1, 2, 0, 3)
    a4_g2 = (1, 0, 3, 2)
    specs = [
        ("C1", 1, [()]),
        ("C2", 2, [cyclic_gen(2)]),
        ("C3", 3, [cyclic_gen(3)]),
        ("C4", 4, [cyclic_gen(4)]),
        ("C2xC2", 4, direct_product_gens(2, 2)),
        ("C5", 5, [cyclic_gen(5)]),
        ("C6", 6, [cyclic_gen(6)]),
        ("S3", 3, dihedral_gens(3)),
        ("C7", 7, [cyclic_gen(7)]),
        ("C8", 8, [cyclic_gen(8)]),
        ("C4xC2", 6, direct_product_gens(4, 2)),
        ("C2^3", 6, direct_product_3_gens(2, 2, 2)),
        ("D4", 4, dihedral_gens(4)),
        ("Q8", 8, [q8_i, q8_j]),
        ("C9", 9, [cyclic_gen(9)]),
        ("C3xC3", 6, direct_product_gens(3, 3)),
        ("C10", 10, [cyclic_gen(10)]),
        ("D5", 5, dihedral_gens(5)),
        ("C11", 11, [cyclic_gen(11)]),
        ("A4", 4, [a4_g1, a4_g2]),
    ]
    groups = []
    for name, deg, gens in specs:
        if name == "C1":
            e = (0,)
            grp = frozenset({e})
        else:
            e, grp = generate_group(deg, gens)
        groups.append((name, e, grp))
    return groups


def subgroups_of_order(e, grp, d):
    if d == 1:
        return [frozenset({e})]
    if d == len(grp):
        return [grp]
    non_id = [g for g in grp if g != e]
    found = []
    for comb in itertools.combinations(non_id, d - 1):
        cand = frozenset((e,) + comb)
        if all(compose(a, b) in cand for a in cand for b in cand):
            found.append(cand)
    return found


def satisfies_lagrange_converse(e, grp):
    n = len(grp)
    for d in range(1, n + 1):
        if n % d == 0 and not subgroups_of_order(e, grp, d):
            return False, d
    return True, None


def has_normal_sylow_3(e, grp):
    n = len(grp)
    p3 = 1
    while n % (p3 * 3) == 0:
        p3 *= 3
    if p3 == 1:
        return None, 0
    sylows = subgroups_of_order(e, grp, p3)
    normal_count = 0
    for sub in sylows:
        if all(compose(g, compose(h, invert(g))) in sub for g in grp for h in sub):
            normal_count += 1
    return normal_count > 0, len(sylows)


def audit_spec(spec):
    stmt = spec["statement"]
    ver = spec["verification"]
    math_terms = ["sigma", "subgroup", "conjecture", "theorem", "group", "prime"]
    present_terms = [t for t in math_terms if t in stmt.lower()]
    disjunction = " or " in ver["criteria"].lower()
    tier_adapter_conflict = (
        ver["tier"] == "tier1_formal" and ver["adapter"] == "exact_numeric_verifier"
    )
    pending_verifier = "pending/" in ver["verifier_repo"]
    local_only = ver["compute_runs_on"] == "contributor_local"
    return {
        "statement_chars": len(stmt),
        "math_definition_terms_in_statement": len(present_terms),
        "tier_adapter_conflict": tier_adapter_conflict,
        "criteria_allows_numeric_bypass": disjunction,
        "pending_verifier_repo": pending_verifier,
        "contributor_local_execution": local_only,
    }


def main():
    spec_audit = audit_spec(SPEC)
    catalog = build_catalog()

    small_groups = [(n, e, g) for (n, e, g) in catalog if len(g) <= 11]
    a4_entry = [(n, e, g) for (n, e, g) in catalog if n == "A4"][0]

    lagrange_small_pass = sum(
        1 for (_, e, g) in small_groups if satisfies_lagrange_converse(e, g)[0]
    )
    a4_lagrange_ok, missing_div = satisfies_lagrange_converse(a4_entry[1], a4_entry[2])

    syl3_small_tested = 0
    syl3_small_pass = 0
    for _, e, g in small_groups:
        ok, _ = has_normal_sylow_3(e, g)
        if ok is not None:
            syl3_small_tested += 1
            if ok:
                syl3_small_pass += 1
    a4_syl3_ok, a4_syl3_count = has_normal_sylow_3(a4_entry[1], a4_entry[2])

    report = {
        "problem_id": SPEC["id"],
        "spec_audit": spec_audit,
        "finite_exact_numeric_bypass_demo": {
            "small_group_isomorphism_classes_order_le_11": len(small_groups),
            "lagrange_converse_pass_order_le_11": f"{lagrange_small_pass}/{len(small_groups)}",
            "lagrange_converse_pass_rate_order_le_11": round(
                lagrange_small_pass / len(small_groups), 4
            ),
            "lagrange_converse_counterexample_A4_order_12": {
                "passes": a4_lagrange_ok,
                "missing_subgroup_order": missing_div,
            },
            "normal_sylow_3_pass_order_le_11": f"{syl3_small_pass}/{syl3_small_tested}",
            "normal_sylow_3_pass_rate_order_le_11": round(
                syl3_small_pass / syl3_small_tested, 4
            ),
            "normal_sylow_3_counterexample_A4_order_12": {
                "passes": a4_syl3_ok,
                "sylow_3_subgroups_count": a4_syl3_count,
            },
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
