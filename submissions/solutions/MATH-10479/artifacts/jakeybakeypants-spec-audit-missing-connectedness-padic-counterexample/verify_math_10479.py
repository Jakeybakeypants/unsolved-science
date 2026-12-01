# Audit of MATH-10479 (Hilbert-Smith conjecture) as literally stated.
# The statement omits 'connected' on the manifold. A disjoint union of 0-dimensional
# manifolds (a countable discrete set) then gives a counterexample: the compact,
# non-Lie group Z_p of p-adic integers acts continuously and faithfully on
# X = disjoint union over n>=1 of Z/p^n, via a.(n,x) = (n, x + a mod p^n).
# Z_p is compact (so locally compact) and totally disconnected, so it is not a Lie group.

def valuation(a, p):
    v = 0
    while a % p == 0:
        a //= p
        v += 1
    return v


def act(a, level, x, p):
    return (a + x) % (p ** level)


def check(p, N):
    # 1. Action axioms on the levels 1..N: (a+b).x = a.(b.x) and 0.x = x.
    M = p ** N
    sample = list(range(0, M, max(1, M // 37)))[:37]
    for lvl in range(1, N + 1):
        for a in sample:
            for b in sample[:9]:
                for x in range(min(p ** lvl, 6)):
                    assert act((a + b) % M, lvl, x, p) == act(a, lvl, act(b, lvl, x, p), p)
    for lvl in range(1, N + 1):
        for x in range(p ** lvl):
            assert act(0, lvl, x, p) == x
    # 2. Faithfulness: every nonzero a (mod p^N) is moved at level valuation(a)+1 (<= N).
    #    For a true p-adic integer a != 0 the valuation is finite, so the same argument holds.
    for a in range(1, M):
        v = valuation(a, p)
        lvl = v + 1
        assert lvl <= N
        assert act(a, lvl, 0, p) != 0   # a moves the point 0 at level lvl
    # 3. Continuity: the stabiliser of a point at level n is p^n Z_p, which is open in Z_p
    #    (the topology is the profinite one), so each orbit map is locally constant.
    # 4. Not a Lie group: Lie groups have no small subgroups, but the nontrivial subgroups
    #    p^k Z_p shrink to 0. Their generators p^k act nontrivially (at level k+1).
    for k in range(N):
        g = p ** k
        assert act(g, k + 1, 0, p) != 0
        assert act(g, k, 0, p) == 0 if k >= 1 else True  # trivial on coarser levels
    return True


for p, N in [(2, 8), (3, 5), (5, 4), (7, 3)]:
    ok = check(p, N)
    print(f"p={p}, truncation N={N}: action axioms OK, kernel trivial (all {p**N - 1} nonzero residues detected), "
          f"p^k generators for k<{N} give arbitrarily small nontrivial subgroups -> {ok}")

print()
print("RESULT: Z_p (compact, totally disconnected, uncountable, fails 'no small subgroups')")
print("acts continuously and faithfully on the 0-dimensional manifold X = disjoint union of Z/p^n.")
print("So the literal statement of MATH-10479 (no connectedness hypothesis) is FALSE.")
print("The same construction with X x R (1-manifold) or X x S^1 gives positive-dimensional counterexamples.")
