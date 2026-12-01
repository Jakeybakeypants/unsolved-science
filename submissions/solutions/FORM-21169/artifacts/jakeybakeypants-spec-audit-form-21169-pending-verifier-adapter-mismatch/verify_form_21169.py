import itertools
import json

SPEC = {
    "id": "FORM-21169",
    "title": "ON SOME OPEN PROBLEMS OF MAHMOUDI AND RENSHAW",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Algebra",
    "statement": (
        "Peer-reviewed open frontier (2014, 0 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21169",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
    "source_url": "https://doi.org/10.4134/bkms.2014.51.4.1015",
}


def is_associative(table, n):
    for a in range(n):
        row_a = table[a]
        for b in range(n):
            ab = row_a[b]
            row_ab = table[ab]
            row_b = table[b]
            for c in range(n):
                if row_ab[c] != row_a[row_b[c]]:
                    return False
    return True


def check_finite_monoids_dedekind_finite(max_n=3):
    monoid_count = 0
    pairs_checked = 0
    counterexamples = 0
    for n in range(1, max_n + 1):
        free_slots = (n - 1) * (n - 1)
        for vals in itertools.product(range(n), repeat=free_slots):
            table = [[0] * n for _ in range(n)]
            for i in range(n):
                table[0][i] = i
                table[i][0] = i
            idx = 0
            for i in range(1, n):
                for j in range(1, n):
                    table[i][j] = vals[idx]
                    idx += 1
            if not is_associative(table, n):
                continue
            monoid_count += 1
            for x in range(n):
                for y in range(n):
                    pairs_checked += 1
                    if table[x][y] == 0 and table[y][x] != 0:
                        counterexamples += 1
    return monoid_count, pairs_checked, counterexamples


def check_transformation_monoid(k):
    elems = list(itertools.product(range(k), repeat=k))
    ident = tuple(range(k))
    pairs_checked = 0
    counterexamples = 0
    for f in elems:
        for g in elems:
            pairs_checked += 1
            fg = tuple(f[g[i]] for i in range(k))
            if fg == ident:
                gf = tuple(g[f[i]] for i in range(k))
                if gf != ident:
                    counterexamples += 1
    return len(elems), pairs_checked, counterexamples


def bicyclic_mul(a, b):
    i, j = a
    k, l = b
    if j >= k:
        return (i, l + j - k)
    return (i + k - j, l)


def check_s_act_torsion_free_vs_condition_p():
    act = {
        (0, 1): 0, (1, 1): 1, (2, 1): 2,
        (0, 0): 2, (1, 0): 2, (2, 0): 2,
    }
    right_cancellable = [s for s in (0, 1) if len({x * s for x in (0, 1)}) == 2]
    torsion_free = True
    for a in (0, 1, 2):
        for b in (0, 1, 2):
            for c in right_cancellable:
                if act[(a, c)] == act[(b, c)] and a != b:
                    torsion_free = False
    cond_p_holds = False
    for c in (0, 1, 2):
        for u in (0, 1):
            for v in (0, 1):
                if act[(c, u)] == 0 and act[(c, v)] == 1 and (u * 0) == (v * 0):
                    cond_p_holds = True
    return torsion_free, cond_p_holds


def main():
    v = SPEC["verification"]
    stmt = SPEC["statement"]
    math_tokens = [tok for tok in stmt.split() if any(op in tok for op in ("=", "+", "*", "^"))]
    pending_verifier = "pending" in v["verifier_repo"]
    tier_adapter_mismatch = (
        v["tier"] == "tier1_formal" and v["adapter"] == "exact_numeric_verifier"
    )
    disjunctive_bypass = " or " in v["criteria"].lower()

    monoid_cnt, monoid_pairs, monoid_ce = check_finite_monoids_dedekind_finite(3)
    t4_size, t4_pairs, t4_ce = check_transformation_monoid(4)

    p = (0, 1)
    q = (1, 0)
    ident = (0, 0)
    pq = bicyclic_mul(p, q)
    qp = bicyclic_mul(q, p)

    tf, cond_p = check_s_act_torsion_free_vs_condition_p()

    report = {
        "problem_id": SPEC["id"],
        "statement_length_chars": len(stmt),
        "statement_math_expressions": len(math_tokens),
        "plural_unspecified_problems": "OPEN PROBLEMS" in SPEC["title"],
        "pending_verifier": pending_verifier,
        "tier_adapter_mismatch": tier_adapter_mismatch,
        "disjunctive_criteria_bypass": disjunctive_bypass,
        "finite_monoids_n_le_3_count": monoid_cnt,
        "finite_monoids_n_le_3_pairs": monoid_pairs,
        "finite_monoids_n_le_3_counterexamples": monoid_ce,
        "full_transformation_monoid_T4_size": t4_size,
        "full_transformation_monoid_T4_pairs": t4_pairs,
        "full_transformation_monoid_T4_counterexamples": t4_ce,
        "bicyclic_pq_equals_1": pq == ident,
        "bicyclic_qp_equals_1": qp == ident,
        "s_act_torsion_free": tf,
        "s_act_condition_p": cond_p,
    }
    print(json.dumps(report, indent=2))
    assert pending_verifier
    assert tier_adapter_mismatch
    assert disjunctive_bypass
    assert monoid_ce == 0 and t4_ce == 0
    assert pq == ident and qp != ident
    assert tf and not cond_p


if __name__ == "__main__":
    main()
