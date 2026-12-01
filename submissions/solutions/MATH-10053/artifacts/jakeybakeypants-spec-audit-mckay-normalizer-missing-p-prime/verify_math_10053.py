import math
from itertools import permutations


def mul(a, b):
    return tuple(a[i] for i in b)


def inv(a):
    r = [0] * len(a)
    for i, x in enumerate(a):
        r[x] = i
    return tuple(r)


def closure(gens, n):
    e = tuple(range(n))
    S = {e}
    fr = [e]
    while fr:
        nf = []
        for x in fr:
            for g in gens:
                y = mul(x, g)
                if y not in S:
                    S.add(y)
                    nf.append(y)
        fr = nf
    return S


def vp(m, p):
    c = 0
    while m % p == 0:
        m //= p
        c += 1
    return c


def sylow(n, p, allp):
    target = p ** vp(math.factorial(n), p)
    e = tuple(range(n))
    gens = []
    P = {e}
    while len(P) < target:
        found = False
        for g in allp:
            if g in P:
                continue
            if not all(mul(mul(g, h), inv(g)) in P for h in gens):
                continue
            # g^p in P
            x = e
            for _ in range(p):
                x = mul(x, g)
            if x not in P:
                continue
            gens.append(g)
            P = closure(gens, n)
            found = True
            break
        assert found
    return P, gens


def partitions(n, m=None):
    if m is None:
        m = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, m), 0, -1):
        for r in partitions(n - k, k):
            yield (k,) + r


def dim(lam):
    n = sum(lam)
    conj = [sum(1 for x in lam if x > j) for j in range(lam[0])]
    prod = 1
    for i, r in enumerate(lam):
        for j in range(r):
            prod *= (r - j - 1) + (conj[j] - i - 1) + 1
    return math.factorial(n) // prod


def num_classes_of_quotient(N, Pderived, n):
    D = list(Pderived)
    rep = lambda g: min(mul(g, d) for d in D)
    reps = {rep(g) for g in N}
    Nl = list(N)
    seen = set()
    cnt = 0
    for r in reps:
        if r in seen:
            continue
        cnt += 1
        for x in Nl:
            seen.add(rep(mul(mul(x, r), inv(x))))
    return cnt


def conj_classes(N):
    Nl = list(N)
    seen = set()
    c = 0
    for g in Nl:
        if g in seen:
            continue
        c += 1
        for x in Nl:
            seen.add(mul(mul(x, g), inv(x)))
    return c


print("Literal statement: |Irr_{p'}(G)| == |Irr(N_G(P))| (no p' restriction on RHS)")
print("Correct McKay    : |Irr_{p'}(G)| == |Irr_{p'}(N_G(P))|")
print("(For N=N_G(P), P normal Sylow in N, Irr_{p'}(N) = Irr(N/P'), so count = #classes of N/P')\n")
print("%-4s %-2s %-7s %-12s %-14s %-12s %s" % ("G", "p", "|N|", "Irr_p'(G)", "Irr(N) literal", "Irr_p'(N)", "literal holds?"))
bad = []
for n in range(3, 7):
    allp = list(permutations(range(n)))
    for p in (2, 3, 5):
        if n < p:
            continue
        P, gens = sylow(n, p, allp)
        Pset = P
        N = {g for g in allp if all(mul(mul(g, h), inv(g)) in Pset for h in gens)}
        lhs = sum(1 for lam in partitions(n) if dim(lam) % p != 0)
        lit = conj_classes(N)
        comms = {mul(mul(a, b), mul(inv(a), inv(b))) for a in P for b in P}
        Pd = closure(list(comms), n)
        corr = num_classes_of_quotient(N, Pd, n)
        ok = lhs == lit
        if not ok:
            bad.append((n, p, lhs, lit, corr))
        print("S%-3d %-2d %-7d %-12d %-14d %-12d %s  (correct McKay holds: %s)" % (n, p, len(N), lhs, lit, corr, ok, lhs == corr))

print()
print("Counterexamples to literal statement:", [("S%d" % b[0], "p=%d" % b[1], "LHS=%d" % b[2], "RHS=%d" % b[3]) for b in bad])
assert any(b[0] == 4 and b[1] == 2 and b[2] == 4 and b[3] == 5 for b in bad)
print("S4, p=2: Irr_{2'}(S4) degrees 1,1,3,3 -> 4, but N_G(P)=D8 has 5 irreducible characters. 4 != 5.")
print("Hence the catalog statement is FALSE as written; a verifier checking it would accept a 'disproof' of McKay.")
