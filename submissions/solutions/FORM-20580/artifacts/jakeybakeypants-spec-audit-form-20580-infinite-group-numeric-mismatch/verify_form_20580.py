import itertools
import math


def build_finite_groups():
    groups = {}

    # Symmetric groups S_2 through S_5
    for n in range(2, 6):
        elems = list(itertools.permutations(range(n)))
        ident = tuple(range(n))

        def make_perm_ops(size):
            def mul(p, q):
                return tuple(p[q[i]] for i in range(size))

            def inv(p):
                res = [0] * size
                for i, v in enumerate(p):
                    res[v] = i
                return tuple(res)

            return mul, inv

        mul_fn, inv_fn = make_perm_ops(n)
        groups[f"S_{n}"] = (elems, ident, mul_fn, inv_fn)

    # Affine groups Aff(Z/mZ) for m in (5, 7, 11)
    for m in (5, 7, 11):
        elems = [
            (u, v)
            for u in range(1, m)
            if math.gcd(u, m) == 1
            for v in range(m)
        ]
        ident = (1, 0)

        def make_aff_ops(mod):
            def mul(x, y):
                return ((x[0] * y[0]) % mod, (x[0] * y[1] + x[1]) % mod)

            def inv(x):
                u_inv = pow(x[0], -1, mod)
                return (u_inv, (-u_inv * x[1]) % mod)

            return mul, inv

        mul_fn, inv_fn = make_aff_ops(m)
        groups[f"Aff(Z/{m}Z)"] = (elems, ident, mul_fn, inv_fn)

    # General linear groups GL_2(F_p) for p in (2, 3)
    for p in (2, 3):
        elems = [
            (a, b, c, d)
            for a in range(p)
            for b in range(p)
            for c in range(p)
            for d in range(p)
            if (a * d - b * c) % p != 0
        ]
        ident = (1, 0, 0, 1)

        def make_gl2_ops(prime):
            def mul(x, y):
                return (
                    (x[0] * y[0] + x[1] * y[2]) % prime,
                    (x[0] * y[1] + x[1] * y[3]) % prime,
                    (x[2] * y[0] + x[3] * y[2]) % prime,
                    (x[2] * y[1] + x[3] * y[3]) % prime,
                )

            def inv(x):
                det = (x[0] * x[3] - x[1] * x[2]) % prime
                d_inv = pow(det, -1, prime)
                return (
                    (x[3] * d_inv) % prime,
                    (-x[1] * d_inv) % prime,
                    (-x[2] * d_inv) % prime,
                    (x[0] * d_inv) % prime,
                )

            return mul, inv

        mul_fn, inv_fn = make_gl2_ops(p)
        groups[f"GL_2(F_{p})"] = (elems, ident, mul_fn, inv_fn)

    return groups


def britton_reduce_bs23(tokens):
    """Exact HNN pinch-reduction (Britton's Lemma) for BS(2,3) = <a,b | a b^2 a^-1 = b^3>."""
    cur = list(tokens)
    changed = True
    while changed:
        changed = False
        merged = []
        for sym, exp in cur:
            if exp == 0:
                changed = True
                continue
            if merged and merged[-1][0] == sym:
                new_exp = merged[-1][1] + exp
                merged.pop()
                if new_exp != 0:
                    merged.append((sym, new_exp))
                changed = True
            else:
                merged.append((sym, exp))
        cur = merged

        out = []
        i = 0
        while i < len(cur):
            if i + 2 < len(cur):
                s0, e0 = cur[i]
                s1, e1 = cur[i + 1]
                s2, e2 = cur[i + 2]
                if s0 == "a" and s1 == "b" and s2 == "a":
                    if e0 > 0 and e2 < 0 and e1 % 2 == 0:
                        if e0 > 1:
                            out.append(("a", e0 - 1))
                        out.append(("b", 3 * (e1 // 2)))
                        if e2 < -1:
                            out.append(("a", e2 + 1))
                        i += 3
                        changed = True
                        continue
                    if e0 < 0 and e2 > 0 and e1 % 3 == 0:
                        if e0 < -1:
                            out.append(("a", e0 + 1))
                        out.append(("b", 2 * (e1 // 3)))
                        if e2 > 1:
                            out.append(("a", e2 - 1))
                        i += 3
                        changed = True
                        continue
            out.append(cur[i])
            i += 1
        cur = out
    return cur


def audit_spec_fields():
    spec = {
        "id": "FORM-20580",
        "title": "Some open problems in infinite group theory",
        "statement": (
            "Peer-reviewed open frontier (2001, 3 citations) in Mathematics > "
            "Algebra. Ready for anti-loophole formalization, benchmarking, or "
            "verifiable breakthroughs."
        ),
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20580",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
    }
    assert len(spec["statement"]) < 200
    assert "problems" in spec["title"].lower()
    assert spec["tier"] == "tier1_formal"
    assert spec["adapter"] == "exact_numeric_verifier"
    assert spec["verifier_repo"].startswith("verifiers/pending/")
    assert " or exact algebraic/numeric verification" in spec["criteria"]
    print("[1] SPEC STRUCTURE DEFECTS:")
    print(f"  - Plural survey title with 0 specified target problems: {spec['title']!r}")
    print(f"  - Boilerplate statement length: {len(spec['statement'])} chars (0 formal predicates)")
    print(f"  - Tier/adapter mismatch: tier={spec['tier']} paired with adapter={spec['adapter']}")
    print(f"  - Pending verifier: {spec['verifier_repo']} + disjunctive 'or exact numeric' bypass")


def audit_bs23_finite_quotient_blindness(groups):
    relator = [("a", 1), ("b", 2), ("a", -1), ("b", -3)]
    commutator_u = [
        ("a", 1), ("b", 1), ("a", -1), ("b", 1),
        ("a", 1), ("b", -1), ("a", -1), ("b", -1),
    ]
    assert len(britton_reduce_bs23(relator)) == 0
    u_reduced = britton_reduce_bs23(commutator_u)
    assert len(u_reduced) == 8

    total_homs = 0
    nonabelian_homs = 0
    false_identity_hits = 0

    for name, (elems, ident, mul, inv) in groups.items():
        inv_map = {x: inv(x) for x in elems}
        sq_map = {x: mul(x, x) for x in elems}
        cu_map = {x: mul(sq_map[x], x) for x in elems}
        for b in elems:
            b2 = sq_map[b]
            b3 = cu_map[b]
            for a in elems:
                if mul(a, b2) == mul(b3, a):
                    total_homs += 1
                    if a != ident and b != ident and mul(a, b) != mul(b, a):
                        nonabelian_homs += 1
                    aba = mul(mul(a, b), inv_map[a])
                    comm = mul(mul(aba, b), mul(inv_map[aba], inv_map[b]))
                    if comm == ident:
                        false_identity_hits += 1

    assert total_homs > 0
    assert nonabelian_homs > 0
    assert false_identity_hits == total_homs

    print("[2] FINITE-QUOTIENT BLINDNESS ON BS(2,3) = <a,b | a b^2 a^-1 = b^3>:")
    print(f"  - Finite groups tested: {len(groups)} ({', '.join(groups.keys())})")
    print(f"  - Homomorphisms BS(2,3) -> G found: {total_homs} ({nonabelian_homs} non-abelian)")
    print(f"  - Finite checks reporting u = [a*b*a^-1, b] == 1: {false_identity_hits}/{total_homs} (100.0%)")
    print(f"  - Exact Britton HNN normal form of u in BS(2,3): {len(u_reduced)} reduced tokens (u != 1)")


def audit_higman_collapse(groups):
    total_homs = 0
    nontrivial_homs = 0

    for elems, ident, mul, _ in groups.values():
        sq_map = {x: mul(x, x) for x in elems}
        adj = {x: [] for x in elems}
        for x in elems:
            for y in elems:
                if mul(x, y) == mul(sq_map[y], x):
                    adj[x].append(y)
        adj_sets = {x: set(ys) for x, ys in adj.items()}
        for a, bs in adj.items():
            for b in bs:
                for c in adj[b]:
                    for d in adj[c]:
                        if a in adj_sets[d]:
                            total_homs += 1
                            if a != ident or b != ident or c != ident or d != ident:
                                nontrivial_homs += 1

    assert total_homs == len(groups)
    assert nontrivial_homs == 0

    print("[3] TOTAL FINITE COLLAPSE ON HIGMAN'S INFINITE GROUP H:")
    print(f"  - Homomorphisms H -> G across {len(groups)} finite groups: {total_homs} total, {nontrivial_homs} non-trivial")
    print("  - Exact finite-quotient numeric verification cannot distinguish infinite H from {1}")


def audit_bounded_order_lagrange_gaming(groups):
    bound_n = 12
    exp_lcm = math.lcm(*range(1, bound_n + 1))
    tested_groups = 0
    tested_elements = 0
    lagrange_passes = 0

    for elems, ident, mul, _ in groups.values():
        if len(elems) <= bound_n:
            tested_groups += 1
            for x in elems:
                tested_elements += 1
                cur = ident
                base = x
                k = exp_lcm
                while k > 0:
                    if k & 1:
                        cur = mul(cur, base)
                    base = mul(base, base)
                    k >>= 1
                if cur == ident:
                    lagrange_passes += 1

    for m in range(1, bound_n + 1):
        tested_groups += 1
        for x in range(m):
            tested_elements += 1
            if (x * exp_lcm) % m == 0:
                lagrange_passes += 1

    assert lagrange_passes == tested_elements
    bs23_power = britton_reduce_bs23([("b", exp_lcm)])
    assert bs23_power == [("b", exp_lcm)]

    print(f"[4] BOUNDED-ORDER NUMERIC GAMING (|G| <= {bound_n}, L = lcm(1 to {bound_n}) = {exp_lcm}):")
    print(f"  - False identity x^L == 1 passes in {lagrange_passes}/{tested_elements} elements across {tested_groups} finite groups (100.0%)")
    print(f"  - Fails in infinite group BS(2,3): b^L reduces to {bs23_power} != 1")


def main():
    groups = build_finite_groups()
    audit_spec_fields()
    audit_bs23_finite_quotient_blindness(groups)
    audit_higman_collapse(groups)
    audit_bounded_order_lagrange_gaming(groups)


if __name__ == "__main__":
    main()
