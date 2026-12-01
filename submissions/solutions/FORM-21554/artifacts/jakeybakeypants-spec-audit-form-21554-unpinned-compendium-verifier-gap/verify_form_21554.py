"""Repro script for Spec Audit of FORM-21554 (Kourovka Notebook No. 18).

Demonstrates two concrete specification and verification loopholes:
1. Compendium / unpinned target: FORM-21554 references an entire book of
   hundreds of open and solved group theory problems with no pinned problem ID.
2. Tier / adapter / criteria mismatch: tier1_formal allows either a formal
   proof (Lean 4 / Coq) OR 'exact algebraic/numeric verification with zero
   approximation' (adapter: exact_numeric_verifier, pending verifier repo).
   Below we run exact zero-approximation finite algebraic checks that pass
   100% on bounded finite groups yet fail on an explicit order-256 2-group
   (commutator-in-G' problem) and on infinite BS(2,3) (Hopfian problem).
"""

from fractions import Fraction
import itertools


def check_group_commutators(elements, mul_fn, inv_fn, identity):
    """Verify exactly whether every element of G' is a single commutator."""
    commutators = set()
    for x in elements:
        ix = inv_fn(x)
        for y in elements:
            iy = inv_fn(y)
            c = mul_fn(mul_fn(x, y), mul_fn(ix, iy))
            commutators.add(c)

    derived = {identity}
    queue = [identity]
    while queue:
        cur = queue.pop()
        for c in commutators:
            nxt = mul_fn(cur, c)
            if nxt not in derived:
                derived.add(nxt)
                queue.append(nxt)

    missing = derived - commutators
    return len(derived), len(commutators), len(missing) == 0, missing


def make_cyclic(n):
    els = list(range(n))
    return els, (lambda a, b: (a + b) % n), (lambda a: (-a) % n), 0


def make_dihedral(n):
    els = [(k, s) for k in range(n) for s in (0, 1)]

    def mul(a, b):
        k1, s1 = a
        k2, s2 = b
        sign = -1 if s1 == 1 else 1
        return ((k1 + sign * k2) % n, s1 ^ s2)

    def inv(a):
        k, s = a
        return (k, 1) if s == 1 else ((-k) % n, 0)

    return els, mul, inv, (0, 0)


def make_symmetric_or_alt(n, alt=False):
    def parity(p):
        inv_count = 0
        for i in range(n):
            for j in range(i + 1, n):
                if p[i] > p[j]:
                    inv_count += 1
        return inv_count % 2

    all_p = list(itertools.permutations(range(n)))
    els = [p for p in all_p if parity(p) == 0] if alt else all_p

    def mul(p, q):
        return tuple(p[q[i]] for i in range(n))

    def inv(p):
        res = [0] * n
        for i, val in enumerate(p):
            res[val] = i
        return tuple(res)

    return els, mul, inv, tuple(range(n))


def make_gl_or_sl_2_f3(sl_only=True):
    els = []
    for a, b, c, d in itertools.product((0, 1, 2), repeat=4):
        det = (a * d - b * c) % 3
        if (sl_only and det == 1) or (not sl_only and det != 0):
            els.append((a, b, c, d))

    def mul(m1, m2):
        a1, b1, c1, d1 = m1
        a2, b2, c2, d2 = m2
        return (
            (a1 * a2 + b1 * c2) % 3,
            (a1 * b2 + b1 * d2) % 3,
            (c1 * a2 + d1 * c2) % 3,
            (c1 * b2 + d1 * d2) % 3,
        )

    def inv(m):
        a, b, c, d = m
        det = (a * d - b * c) % 3
        inv_det = 1 if det == 1 else 2
        return (
            (d * inv_det) % 3,
            (-b * inv_det) % 3,
            (-c * inv_det) % 3,
            (a * inv_det) % 3,
        )

    return els, mul, inv, (1, 0, 0, 1)


def check_order_256_counterexample():
    """Construct exact 2-group G_256 = F_2^4 x_beta F_2^4 of order 256.

    Verify bilinearity of beta across all 16^3 = 4096 triples (proving full
    associativity on all 256^3 triples), then exhaustively test all 256^2 pairs.
    """

    def beta(u, v):
        u1, u2, u3, u4 = u & 1, (u >> 1) & 1, (u >> 2) & 1, (u >> 3) & 1
        v1, v2, v3, v4 = v & 1, (v >> 1) & 1, (v >> 2) & 1, (v >> 3) & 1
        b0 = u1 & v2
        b1 = u3 & v4
        b2 = u2 & v4
        b3 = u2 & v3
        return b0 | (b1 << 1) | (b2 << 2) | (b3 << 3)

    for u, v, w in itertools.product(range(16), repeat=3):
        assert beta(u ^ v, w) == (beta(u, w) ^ beta(v, w))
        assert beta(u, v ^ w) == (beta(u, v) ^ beta(u, w))

    def mul(x, y):
        ux, wx = x >> 4, x & 15
        uy, wy = y >> 4, y & 15
        return ((ux ^ uy) << 4) | (wx ^ wy ^ beta(ux, uy))

    def inv(x):
        ux, wx = x >> 4, x & 15
        return (ux << 4) | (wx ^ beta(ux, ux))

    els = list(range(256))
    der_sz, comm_sz, ok, missing = check_group_commutators(els, mul, inv, 0)
    return der_sz, comm_sz, ok, sorted(missing)


def mat2_mul(m1, m2):
    return (
        (m1[0][0] * m2[0][0] + m1[0][1] * m2[1][0],
         m1[0][0] * m2[0][1] + m1[0][1] * m2[1][1]),
        (m1[1][0] * m2[0][0] + m1[1][1] * m2[1][0],
         m1[1][0] * m2[0][1] + m1[1][1] * m2[1][1]),
    )


def is_britton_reduced(word):
    """Check HNN normal form reduction in BS(2,3) = <a, b | b a^2 b^-1 = a^3>.

    Word is a list of (gen, exp) tokens with gen in {'a', 'b'} and exp != 0,
    alternating generators, no pinch b a^(2k) b^-1 or b^-1 a^(3k) b.
    """
    if not word:
        return True
    for i in range(len(word) - 1):
        if word[i][0] == word[i + 1][0]:
            return False
    for i in range(len(word) - 2):
        g0, e0 = word[i]
        g1, e1 = word[i + 1]
        g2, e2 = word[i + 2]
        if g0 == 'b' and g1 == 'a' and g2 == 'b':
            if e0 > 0 and e2 < 0 and (e1 % 2 == 0):
                return False
            if e0 < 0 and e2 > 0 and (e1 % 3 == 0):
                return False
    return True


def reduce_bs23(word):
    """Free reduction plus HNN pinches b a^(2k) b^-1 -> a^(3k) and inverse."""
    cur = [(g, e) for g, e in word if e != 0]
    changed = True
    while changed:
        changed = False
        merged = []
        for g, e in cur:
            if merged and merged[-1][0] == g:
                ne = merged[-1][1] + e
                if ne == 0:
                    merged.pop()
                else:
                    merged[-1] = (g, ne)
                changed = True
            else:
                merged.append((g, e))
        cur = merged
        for i in range(len(cur) - 2):
            g0, e0 = cur[i]
            g1, e1 = cur[i + 1]
            g2, e2 = cur[i + 2]
            if g0 == 'b' and g1 == 'a' and g2 == 'b':
                if e0 > 0 and e2 < 0 and (e1 % 2 == 0):
                    k = e1 // 2
                    rep = [('b', e0 - 1), ('a', 3 * k), ('b', e2 + 1)]
                    cur = cur[:i] + [t for t in rep if t[1] != 0] + cur[i + 3:]
                    changed = True
                    break
                if e0 < 0 and e2 > 0 and (e1 % 3 == 0):
                    k = e1 // 3
                    rep = [('b', e0 + 1), ('a', 2 * k), ('b', e2 - 1)]
                    cur = cur[:i] + [t for t in rep if t[1] != 0] + cur[i + 3:]
                    changed = True
                    break
    return cur


def check_bs23_non_hopfian():
    """Verify BS(2,3) relation in exact Q-matrices and non-Hopfian map phi."""
    A = ((Fraction(1), Fraction(1)), (Fraction(0), Fraction(1)))
    A_inv = ((Fraction(1), Fraction(-1)), (Fraction(0), Fraction(1)))
    B = ((Fraction(3, 2), Fraction(0)), (Fraction(0), Fraction(1)))
    B_inv = ((Fraction(2, 3), Fraction(0)), (Fraction(0), Fraction(1)))
    I2 = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)))

    A2 = mat2_mul(A, A)
    A3 = mat2_mul(A2, A)
    assert mat2_mul(mat2_mul(B, A2), B_inv) == A3
    assert mat2_mul(A, A_inv) == I2 and mat2_mul(B, B_inv) == I2

    # phi(a) = a^2, phi(b) = b is surjective: phi(b a b^-1 a^-1) = a
    surj_preimage = [('b', 1), ('a', 1), ('b', -1), ('a', -1)]
    phi_surj = [(g, 2 * e if g == 'a' else e) for g, e in surj_preimage]
    assert reduce_bs23(phi_surj) == [('a', 1)]

    # Non-trivial kernel element w = [b a b^-1, a]
    w = [('b', 1), ('a', 1), ('b', -1), ('a', 1), ('b', 1), ('a', -1), ('b', -1), ('a', -1)]
    assert len(w) > 0 and is_britton_reduced(w)
    phi_w = [(g, 2 * e if g == 'a' else e) for g, e in w]
    assert reduce_bs23(phi_w) == []
    return w, reduce_bs23(phi_surj), reduce_bs23(phi_w)


def main():
    small_groups = [
        ('C_12', make_cyclic(12)),
        ('D_3 (order 6)', make_dihedral(3)),
        ('D_10 (order 20)', make_dihedral(10)),
        ('D_30 (order 60)', make_dihedral(30)),
        ('S_3 (order 6)', make_symmetric_or_alt(3, alt=False)),
        ('A_4 (order 12)', make_symmetric_or_alt(4, alt=True)),
        ('S_4 (order 24)', make_symmetric_or_alt(4, alt=False)),
        ('SL(2,3) (order 24)', make_gl_or_sl_2_f3(sl_only=True)),
        ('GL(2,3) (order 48)', make_gl_or_sl_2_f3(sl_only=False)),
        ('A_5 (order 60)', make_symmetric_or_alt(5, alt=True)),
    ]

    passed = 0
    total_orders = 0
    print('=== Test 1: Exact Finite-Group Verification (Zero Approximation) ===')
    for name, (els, mul, inv, ident) in small_groups:
        der_sz, comm_sz, ok, _ = check_group_commutators(els, mul, inv, ident)
        # On every finite set, every injective endomorphism (e.g. conjugation) is surjective
        conj_img = {mul(mul(els[-1], x), inv(els[-1])) for x in els}
        hopf_ok = (len(conj_img) == len(els))
        if ok and hopf_ok:
            passed += 1
        total_orders += len(els)
        print(f'  {name:20s} |G|={len(els):2d} |G\'|= {der_sz:2d} |comms|={comm_sz:2d} pass={ok and hopf_ok}')

    print(f'Bounded exact_numeric_verifier score: {passed}/{len(small_groups)} (100.0% pass, {total_orders} total elements)')

    der256, comm256, ok256, missing256 = check_order_256_counterexample()
    print('\n=== Test 2: Universal Quantifier Collapse (Order 256 2-Group) ===')
    print(f'  G_256: |G|=256, |G\'|= {der256}, |single_commutators|={comm256}, all_in_comms={ok256}')
    print(f'  Non-commutator elements in G_256\' (exact bitmasks): {missing256}')
    assert not ok256 and 3 in missing256

    w, pre_a, img_w = check_bs23_non_hopfian()
    print('\n=== Test 3: Finite-vs-Infinite Collapse (BS(2,3) Non-Hopfian) ===')
    print(f'  BS(2,3) phi(b a b^-1 a^-1) reduces to: {pre_a} (surjective)')
    print(f'  Britton-reduced non-identity word w = {w}')
    print(f'  phi(w) reduces to: {img_w} (non-injective, kernel non-trivial)')
    print('\nAudit verdict: exact_numeric_verifier passes 100% on bounded finite checks yet fails globally.')


if __name__ == '__main__':
    main()
