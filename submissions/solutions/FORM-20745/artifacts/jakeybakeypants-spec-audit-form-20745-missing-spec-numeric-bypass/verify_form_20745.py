"""Spec audit repro for FORM-20745.

Demonstrates three concrete specification defects:
1. Generic survey-wrapper statement with no target conjecture and a pending verifier.
2. Disjunctive tier1_formal / exact_numeric_verifier bypass: exact rational enumeration
   on finite groups satisfies 'exact algebraic/numeric verification with zero approximation'
   without proving universal finite-group or infinite profinite statements.
3. Unspecified generator-bias observable and parameter k: distinct bias metrics diverge
   even across groups of identical order (C_6 vs S_3).
"""

from fractions import Fraction
from itertools import product


SPEC_SNAPSHOT = {
    "id": "FORM-20745",
    "title": "Bias of group generators in finite and profinite groups: known results and open problems",
    "statement": "Peer-reviewed open frontier (2015, 1 citations) in Mathematics > Algebra. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-20745",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}


def analyze_group_k_tuples(name, elements, mul_fn, identity, k=2):
    """Compute exact V_k(G) first-coordinate generator distribution using exact rationals."""
    n = len(elements)

    def closure_size(gens):
        reached = {identity}
        frontier = [identity]
        for g in gens:
            if g not in reached:
                reached.add(g)
                frontier.append(g)
        while frontier:
            cur = frontier.pop()
            for g in gens:
                nxt1 = mul_fn(cur, g)
                if nxt1 not in reached:
                    reached.add(nxt1)
                    frontier.append(nxt1)
                nxt2 = mul_fn(g, cur)
                if nxt2 not in reached:
                    reached.add(nxt2)
                    frontier.append(nxt2)
        return len(reached)

    counts = {e: 0 for e in elements}
    total_vk = 0
    for tup in product(elements, repeat=k):
        if closure_size(tup) == n:
            counts[tup[0]] += 1
            total_vk += 1

    uniform = Fraction(1, n)
    probs = {e: Fraction(counts[e], total_vk) for e in elements}
    assert sum(probs.values()) == Fraction(1, 1)

    tv_bias = Fraction(1, 2) * sum(abs(probs[e] - uniform) for e in elements)
    min_p = min(probs.values())
    max_p = max(probs.values())
    ratio = (max_p / min_p) if min_p > 0 else None

    return {
        "name": name,
        "order": n,
        "k": k,
        "vk_size": total_vk,
        "p_identity": probs[identity],
        "tv_bias": tv_bias,
        "max_p": max_p,
        "min_p": min_p,
        "ratio": ratio,
    }


def make_cyclic(m):
    return list(range(m)), (lambda a, b: (a + b) % m), 0


def make_c2_x_c2():
    elements = [(0, 0), (1, 0), (0, 1), (1, 1)]
    return elements, (lambda a, b: (a[0] ^ b[0], a[1] ^ b[1])), (0, 0)


def make_s3():
    elements = [
        (0, 1, 2),
        (1, 0, 2),
        (0, 2, 1),
        (2, 1, 0),
        (1, 2, 0),
        (2, 0, 1),
    ]

    def mul(p, q):
        return (p[q[0]], p[q[1]], p[q[2]])

    return elements, mul, (0, 1, 2)


def main():
    print("=== FORM-20745 Spec Audit Repro ===")
    assert "pending/" in SPEC_SNAPSHOT["verifier_repo"]
    assert " or " in SPEC_SNAPSHOT["criteria"]
    assert SPEC_SNAPSHOT["tier"] == "tier1_formal"
    assert SPEC_SNAPSHOT["adapter"] == "exact_numeric_verifier"
    print("1. Spec defects confirmed: generic survey wrapper, pending verifier, disjunctive exact_numeric_verifier.")

    # Proof 1: Exact finite quotient tower for the 2-adic profinite group Z_2
    print("\n2. Exact-numeric bypass on finite quotients Z/(2^n)Z (k=2):")
    for exp in (1, 2, 3, 4):
        m = 2 ** exp
        elems, mul, ident = make_cyclic(m)
        res = analyze_group_k_tuples(f"Z/{m}Z", elems, mul, ident, k=2)
        assert res["vk_size"] == 3 * (2 ** (2 * exp - 2))
        assert res["tv_bias"] == Fraction(1, 6)
        assert res["ratio"] == Fraction(2, 1)
        print(
            f"   {res['name']:6s}: |V_2|={res['vk_size']:3d}, "
            f"p(e)={res['p_identity']}, TV_bias={res['tv_bias']}, max/min={res['ratio']}"
        )

    # Proof 2: False generalization & observable ambiguity across non-cyclic / non-abelian groups
    c2_x_c2 = analyze_group_k_tuples("C2xC2", *make_c2_x_c2(), k=2)
    c6 = analyze_group_k_tuples("C6", *make_cyclic(6), k=2)
    s3 = analyze_group_k_tuples("S3", *make_s3(), k=2)

    assert c2_x_c2["vk_size"] == 6
    assert c2_x_c2["p_identity"] == Fraction(0, 1)
    assert c2_x_c2["tv_bias"] == Fraction(1, 4)

    assert c6["vk_size"] == 24
    assert s3["vk_size"] == 18
    assert c6["tv_bias"] == s3["tv_bias"] == Fraction(1, 6)
    assert c6["p_identity"] == Fraction(1, 12) and c6["ratio"] == Fraction(3, 1)
    assert s3["p_identity"] == Fraction(0, 1) and s3["ratio"] is None

    print("\n3. Observable ambiguity on groups of identical order 6 (k=2):")
    for res in (c2_x_c2, c6, s3):
        ratio_txt = str(res["ratio"]) if res["ratio"] is not None else "infinity"
        print(
            f"   {res['name']:6s} (|G|={res['order']}): |V_2|={res['vk_size']:2d}, "
            f"p(e)={str(res['p_identity']):4s}, TV_bias={res['tv_bias']}, max/min={ratio_txt}"
        )
    print("   -> C6 and S3 have identical TV_bias (1/6), yet p(e) and max/min ratio diverge (3 vs infinity).")

    # Proof 3: Sensitivity to unspecified tuple size k
    print("\n4. Sensitivity to unspecified generator-tuple size k on C2:")
    for k in (1, 2, 3, 4):
        res = analyze_group_k_tuples("C2", *make_cyclic(2), k=k)
        expected_tv = Fraction(1, 2 * (2 ** k - 1))
        assert res["tv_bias"] == expected_tv
        print(f"   C2 (k={k}): |V_k|={res['vk_size']:2d}, TV_bias={res['tv_bias']}")

    print("\nAudit proof complete: zero-approximation rational checks pass on finite cases while leaving universal/profinite claims completely unverified.")


if __name__ == "__main__":
    main()
