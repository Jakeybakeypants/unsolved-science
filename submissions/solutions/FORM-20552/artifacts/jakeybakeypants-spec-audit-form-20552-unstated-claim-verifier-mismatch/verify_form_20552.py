import itertools
import math

SPEC = {
    "id": "FORM-20552",
    "title": "On an open problem of Guo-Skiba",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Algebra",
    "statement": (
        "Peer-reviewed open frontier (2016, 3 citations) in Mathematics > Algebra. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20552",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    },
    "source_url": "https://doi.org/10.1007/s11464-016-0572-5",
}


def audit_spec_metadata():
    stmt = SPEC["statement"].lower()
    math_tokens = [
        "group", "subgroup", "ring", "field", "theorem", "conjecture",
        "forall", "exists", "iff", "prove", "sylow", "normal",
    ]
    found_tokens = [tok for tok in math_tokens if tok in stmt]
    has_pending_verifier = SPEC["verification"]["verifier_repo"].startswith("verifiers/pending/")
    tier_adapter_mismatch = (
        SPEC["verification"]["tier"] == "tier1_formal"
        and SPEC["verification"]["adapter"] == "exact_numeric_verifier"
    )
    has_disjunctive_escape = " or exact algebraic/numeric verification" in SPEC["verification"]["criteria"]
    print("[1] SPEC INTEGRITY AUDIT (FORM-20552)")
    print(f"    statement_length_chars      : {len(SPEC['statement'])}")
    print(f"    problem_specific_math_terms : {len(found_tokens)} {found_tokens}")
    print(f"    pending_verifier_repo       : {has_pending_verifier} ({SPEC['verification']['verifier_repo']})")
    print(f"    tier1_vs_numeric_adapter    : {tier_adapter_mismatch}")
    print(f"    disjunctive_proof_bypass    : {has_disjunctive_escape}")
    assert len(found_tokens) == 0
    assert has_pending_verifier and tier_adapter_mismatch and has_disjunctive_escape


def mat_mul(a, b):
    n = len(a)
    return [
        [sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)]
        for i in range(n)
    ]


def mat_sub(a, b):
    n = len(a)
    return [[a[i][j] - b[i][j] for j in range(n)] for i in range(n)]


def commutator(a, b):
    return mat_sub(mat_mul(a, b), mat_mul(b, a))


def sq_frobenius(a):
    return sum(x * x for row in a for x in row)


def test_matrix_identity_loophole():
    # Universal claim C1: forall n >= 1, forall A, B, C in M_n(Z): [[A, B]^2, C] = 0.
    # True identically for n = 2 (Hall-Wagner identity), false for n >= 3.
    vals = [-1, 0, 1]
    mats_2x2 = [
        [[a, b], [c, d]]
        for a, b, c, d in itertools.product(vals, repeat=4)
    ]
    # Deterministic exact sample of 4096 triples (16 x 16 x 16) from M_2(Z)
    subset = mats_2x2[::5]
    total_2x2 = 0
    passed_2x2 = 0
    for a in subset:
        for b in subset:
            x = commutator(a, b)
            x2 = mat_mul(x, x)
            for c in subset:
                total_2x2 += 1
                res = commutator(x2, c)
                if sq_frobenius(res) == 0:
                    passed_2x2 += 1

    # Explicit 3x3 integer counterexample: A = E12, B = E21, C = E13
    a3 = [[0, 1, 0], [0, 0, 0], [0, 0, 0]]
    b3 = [[0, 0, 0], [1, 0, 0], [0, 0, 0]]
    c3 = [[0, 0, 1], [0, 0, 0], [0, 0, 0]]
    x3 = commutator(a3, b3)
    res3 = commutator(mat_mul(x3, x3), c3)
    norm3 = sq_frobenius(res3)

    print("\n[2] MATRIX ALGEBRA BOUNDED-VERIFIER LOOPHOLE")
    print(f"    claim                       : forall n, A,B,C in M_n(Z): [[A,B]^2, C] = 0")
    print(f"    exact_2x2_cases_tested      : {total_2x2}")
    print(f"    exact_2x2_pass_rate         : {passed_2x2}/{total_2x2} ({100.0 * passed_2x2 / total_2x2:.2f}%)")
    print(f"    exact_3x3_counterexample_sq : {norm3} (nonzero residual = {res3})")
    assert passed_2x2 == total_2x2 and norm3 > 0


def prime_factors(n):
    factors = {}
    d = 2
    m = n
    while d * d <= m:
        while m % d == 0:
            factors[d] = factors.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        factors[m] = factors.get(m, 0) + 1
    return factors


def sylow_candidates(n, p, exp):
    cofactor = n // (p ** exp)
    return [k for k in range(1, cofactor + 1) if cofactor % k == 0 and k % p == 1]


def is_provably_nonsimple_below_60(n):
    pf = prime_factors(n)
    if len(pf) == 1:
        p, exp = next(iter(pf.items()))
        return exp >= 2
    cands = {p: sylow_candidates(n, p, exp) for p, exp in pf.items()}
    for p, ks in cands.items():
        if ks == [1]:
            return True
        if len(ks) == 2 and ks[0] == 1:
            k_alt = ks[1]
            if n > math.factorial(k_alt):
                return True
    # Element counting for primes with exp == 1 (Sylow p-subgroups intersect trivially)
    if n == 12:
        # n_3 = 4 gives 8 elements of order 3, leaving 4 elements (unique Sylow 2-subgroup)
        return (12 - 4 * (3 - 1)) == 4
    if n == 30:
        # n_5 = 6 and n_3 = 10 requires 24 + 20 + 1 = 45 > 30 elements
        return (6 * 4 + 10 * 2 + 1) > 30
    if n == 56:
        # n_7 = 8 gives 48 elements of order 7, leaving 8 elements (unique Sylow 2-subgroup)
        return (56 - 8 * (7 - 1)) == 8
    return False


def is_even_perm(perm):
    inv = 0
    for i in range(len(perm)):
        for j in range(i + 1, len(perm)):
            if perm[i] > perm[j]:
                inv += 1
    return inv % 2 == 0


def perm_comp(a, b):
    return tuple(a[b[i]] for i in range(len(a)))


def perm_inv(a):
    out = [0] * len(a)
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def test_finite_group_loophole():
    composites = [n for n in range(4, 60) if len(prime_factors(n)) > 1 or next(iter(prime_factors(n).values())) >= 2]
    nonsimple_count = sum(1 for n in composites if is_provably_nonsimple_below_60(n))

    a5 = [p for p in itertools.permutations(range(5)) if is_even_perm(p)]
    invs = {g: perm_inv(g) for g in a5}
    unseen = set(a5)
    classes = []
    while unseen:
        rep = next(iter(unseen))
        cls = {perm_comp(perm_comp(g, rep), invs[g]) for g in a5}
        classes.append(cls)
        unseen -= cls
    class_sizes = sorted(len(c) for c in classes)
    # Class of identity has size 1; normal subgroups are unions of conjugacy classes containing identity
    other_sizes = class_sizes[1:]
    valid_normal_orders = []
    for mask in range(1 << len(other_sizes)):
        s = 1 + sum(other_sizes[i] for i in range(len(other_sizes)) if (mask >> i) & 1)
        if 60 % s == 0:
            valid_normal_orders.append(s)

    print("\n[3] FINITE-GROUP BOUNDED-ORDER LOOPHOLE (GUO-SKIBA DOMAIN)")
    print(f"    composite_orders_4_to_59    : {len(composites)}")
    print(f"    provably_nonsimple_4_to_59  : {nonsimple_count}/{len(composites)} ({100.0 * nonsimple_count / len(composites):.2f}%)")
    print(f"    A5_order                    : {len(a5)}")
    print(f"    A5_conjugacy_class_sizes    : {class_sizes}")
    print(f"    A5_normal_subgroup_orders   : {valid_normal_orders} (simple, non-solvable)")
    assert nonsimple_count == len(composites)
    assert len(a5) == 60 and valid_normal_orders == [1, 60]


if __name__ == "__main__":
    audit_spec_metadata()
    test_matrix_identity_loophole()
    test_finite_group_loophole()
