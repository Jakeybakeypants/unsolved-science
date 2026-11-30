#!/usr/bin/env python3
"""Lifted-product (LP) codes of two column-weight-2 matrices over a finite group: construction,
the short-cycle distance bound of proof.md, and exact distances.

Standard library only. The exact-distance search calls cluster_search.c (same folder), which is the
exhaustive connected-cluster search written for the earlier submission
jakeybakeypants-m3-weight6-rate-barrier (PHYS-0001) and is reused here unchanged apart from larger
array limits.

Conventions (R = F_2[G], |G| = l; proof.md uses the same):
  A is m1 x n1 over R and acts on the LEFT, B is m2 x n2 over R and acts on the RIGHT.
  Qubits: Q1 = R^{n1 x n2} (index (j1, j2, h)) and Q2 = R^{m1 x m2} (index (i1, i2, h)).
  d1(u, w) = A u + w B   in R^{m1 x n2}   (rows of H_X are indexed by (i1, j2, h))
  d2(v)    = (v B, A v)  for v in R^{n1 x m2}   (rows of H_Z are the images of the basis (j1, i2, h))
  d1 d2 = A v B + A v B = 0, because left and right multiplication commute.
A matrix is given as a list of columns; a column is a list of terms (row, g), meaning the entry in that
row contains the group element g.

Commands (results go to results.json; all seeds fixed):
  selftest                              rebuilds the merged [[1100,226,8]] code; C search vs brute force
  theorem-check [trials=400]            exact distances of random codes against the bound t* of Theorem 1
  scan  bouquet|dipole [samples] [tlimit]            one code per group, voltages chosen by girth and t*
  best  bouquet|dipole [samples] [pairs] [tlimit]    several codes per group, keeps the largest distance
  crosscheck                            the three 1 x 2 codes of pull request 1359, against t*
  fit                                   least-squares fits of the 'best' distances
  table                                 the README table from results.json
"""
import itertools, json, math, os, random, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(tempfile.gettempdir(), "cluster_search_lp_cycle")
RESULTS = os.path.join(HERE, "results.json")

# ----------------------------------------------------------------------------- GF(2) helpers
def to_int(row):
    v = 0
    for q in row: v ^= 1 << q
    return v

def bits(v):
    out = []
    while v:
        low = v & -v; out.append(low.bit_length() - 1); v ^= low
    return out

def echelon(vs):
    b = {}
    for v in vs:
        while v:
            h = v.bit_length() - 1
            if h in b: v ^= b[h]
            else: b[h] = v; break
    return b

def reduce(v, b):
    while v:
        h = v.bit_length() - 1
        if h not in b: return v
        v ^= b[h]
    return 0

def nullspace(rows, n):
    piv = {}                                  # pivot column -> fully reduced row
    for r in rows:
        for col in list(piv):
            if (r >> col) & 1: r ^= piv[col]
        if r:
            col = (r & -r).bit_length() - 1
            for c in piv:
                if (piv[c] >> col) & 1: piv[c] ^= r
            piv[col] = r
    out = []
    for free in range(n):
        if free in piv: continue
        x = 1 << free
        for col, pr in piv.items():
            if (pr >> free) & 1: x |= 1 << col
        out.append(x)
    return out

# ----------------------------------------------------------------------------- groups
class Group:
    def __init__(self, name, elems, mulf):
        self.name = name; self.l = len(elems)
        idx = {e: i for i, e in enumerate(elems)}
        self.mul = [[idx[mulf(a, b)] for b in elems] for a in elems]
        e = [i for i in range(self.l) if all(self.mul[i][j] == j for j in range(self.l))]
        assert len(e) == 1 and e[0] == 0, "identity must be element 0"
        self.inv = [self.mul[i].index(0) for i in range(self.l)]
        self.abelian = all(self.mul[i][j] == self.mul[j][i] for i in range(self.l) for j in range(i))

def cyclic(n): return Group(f"Z{n}", list(range(n)), lambda a, b: (a + b) % n)
def abelian2(a, b):
    return Group(f"Z{a}xZ{b}", [(x, y) for x in range(a) for y in range(b)],
                 lambda s, t: ((s[0] + t[0]) % a, (s[1] + t[1]) % b))
def metacyclic(p, q, r):
    """Z_p x| Z_q with (a1,b1)(a2,b2) = (a1 + r^b1 a2, b1 + b2); r^q = 1 mod p. Dihedral: q = 2, r = -1."""
    assert pow(r, q, p) == 1
    name = f"D{p}" if (q == 2 and r == p - 1) else f"Z{p}:Z{q}(r={r})"
    return Group(name, [(a, b) for a in range(p) for b in range(q)],
                 lambda s, t: ((s[0] + pow(r, s[1], p) * t[0]) % p, (s[1] + t[1]) % q))
def dihedral(m): return metacyclic(m, 2, m - 1)
def frobenius(p, q):
    r = next(x for x in range(2, p) if pow(x, q, p) == 1 and all(pow(x, e, p) != 1 for e in range(1, q)))
    return metacyclic(p, q, r)
def sl2(p):
    els = [(a, b, c, d) for a in range(p) for b in range(p) for c in range(p) for d in range(p)
           if (a * d - b * c) % p == 1]
    els.remove((1, 0, 0, 1)); els.insert(0, (1, 0, 0, 1))
    return Group(f"SL(2,{p})", els, lambda s, t: ((s[0]*t[0] + s[1]*t[2]) % p, (s[0]*t[1] + s[1]*t[3]) % p,
                                                    (s[2]*t[0] + s[3]*t[2]) % p, (s[2]*t[1] + s[3]*t[3]) % p))

# ----------------------------------------------------------------------------- the code
def shape(M):
    return 1 + max(i for col in M for i, _ in col), len(M)

def lp_code(G, A, B):
    """Rows of H_X and H_Z (lists of qubit indices) and n for LP(A, B)."""
    l, mul, inv = G.l, G.mul, G.inv
    m1, n1 = shape(A); m2, n2 = shape(B)
    q1 = lambda j1, j2, h: (j1 * n2 + j2) * l + h
    q2 = lambda i1, i2, h: (n1 * n2 + i1 * m2 + i2) * l + h
    n = (n1 * n2 + m1 * m2) * l
    HX = {}
    for j1 in range(n1):                      # A u: qubit (j1,j2,h) lies in X-check (i1, j2, g h)
        for i1, g in A[j1]:
            for j2 in range(n2):
                for h in range(l): HX.setdefault((i1, j2, mul[g][h]), []).append(q1(j1, j2, h))
    for j2 in range(n2):                      # w B: qubit (i1,i2,h) lies in X-check (i1, j2, h g)
        for i2, g in B[j2]:
            for i1 in range(m1):
                for h in range(l): HX.setdefault((i1, j2, mul[h][g]), []).append(q2(i1, i2, h))
    HZ = []
    for j1 in range(n1):
        for i2 in range(m2):
            for h in range(l):
                row = []
                for j2 in range(n2):
                    for i, g in B[j2]:
                        if i == i2: row.append(q1(j1, j2, mul[h][g]))
                for i1, g in A[j1]: row.append(q2(i1, i2, mul[g][h]))
                HZ.append(row)
    def clean(r):                             # cancel repeated qubits (mod 2)
        c = {}
        for q in r: c[q] = c.get(q, 0) ^ 1
        return sorted(q for q, v in c.items() if v)
    HXl = [clean(HX.get((i1, j2, h), [])) for i1 in range(m1) for j2 in range(n2) for h in range(l)]
    return n, HXl, [clean(r) for r in HZ]

def graph_A(G, A):
    """Gamma_A: vertices (i1, h) -> i1*l + h, edges (j1, h) -> j1*l + h; edge (j1,h) is incident to
    (i1, g h) for each term (i1, g) of column j1. Its cycle space is ker(A) in R^{n1}."""
    l = G.l
    return shape(A)[0] * l, [tuple(i * l + G.mul[g][h] for i, g in col) for col in A for h in range(l)]

def graph_B(G, B):
    """Gamma_B: edge (j2, h) is incident to (i2, h g^-1) for each term (i2, g) of column j2.
    Its cycle space is {y in R^{n2} : y B^* = 0}, the row vectors killed by the Z-checks."""
    l = G.l
    return shape(B)[0] * l, [tuple(i * l + G.mul[h][G.inv[g]] for i, g in col) for col in B for h in range(l)]

def css_params(n, HX, HZ):
    hx, hz = [to_int(r) for r in HX], [to_int(r) for r in HZ]
    ex = echelon(hx)
    viol = 0
    for a in hz:
        for b in hx:
            if (a & b).bit_count() & 1: viol += 1
    ez = echelon(hz)
    deg = [0] * n
    for r in HX + HZ:
        for q in r: deg[q] += 1
    return {"n": n, "k": n - len(ex) - len(ez), "rank_HX": len(ex), "rank_HZ": len(ez),
            "commutation_violations": viol, "max_check_weight": max(len(r) for r in HX + HZ),
            "min_check_weight": min(len(r) for r in HX + HZ), "max_qubit_degree": max(deg)}, ex, ez

# ----------------------------------------------------------------------------- short cycles
def components(V, edges):
    par = list(range(V))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for u, v in edges: par[f(u)] = f(v)
    return len({f(x) for x in range(V)})

def cycle_span_profile(V, edges, tmax=None):
    """rank[t] = dimension of the span of all cycles of length <= t (as edge sets, over F_2).
    For every root r take a BFS tree; a non-tree edge e = (x, y) gives the closed walk
    path(r,x) + e + path(y,r) of length depth(x) + depth(y) + 1 =: level. The span of all cycles of
    length <= t equals the span of these vectors of level <= t over all roots (proof.md, Lemma 3).
    Returns (beta, {t: rank}, generators sorted by level) with beta = |E| - |V| + #components."""
    E = len(edges); beta = E - V + components(V, edges)
    adj = [[] for _ in range(V)]
    for e, (u, v) in enumerate(edges): adj[u].append((v, e)); adj[v].append((u, e))
    gens = []
    for r in range(V):
        depth = {r: 0}; path = {r: 0}; tree = set(); order = [r]
        for x in order:
            for y, e in adj[x]:
                if y not in depth:
                    depth[y] = depth[x] + 1; path[y] = path[x] | (1 << e); tree.add(e); order.append(y)
        seen = set()
        for x in order:
            for y, e in adj[x]:
                if e in tree or e in seen: continue
                seen.add(e)
                lev = depth[x] + depth[y] + 1
                if tmax is None or lev <= tmax: gens.append((lev, path[x] ^ path[y] ^ (1 << e)))
    gens.sort(key=lambda t: t[0])
    basis = {}; prof = {}; kept = []
    for lev, v in gens:
        if len(basis) == beta and tmax is None: prof.setdefault(lev, beta); break
        w = reduce(v, basis)
        if w: basis[w.bit_length() - 1] = w; kept.append((lev, v))
        prof[lev] = len(basis)
    return beta, prof, kept

def short_cycle_bound(V, edges, m_other, n_other):
    """t* = least t with n_other * rank[t] > m_other * beta (Theorem 1: the distance is <= t*)."""
    beta, prof, kept = cycle_span_profile(V, edges)
    girth = min(prof) if prof else None
    for t in sorted(prof):
        if n_other * prof[t] > m_other * beta:
            return {"beta": beta, "girth": girth, "t_star": t, "rank_at_t_star": prof[t],
                    "profile": {str(k): prof[k] for k in sorted(prof) if k <= t}}, kept
    raise RuntimeError("cycles do not span more than the required fraction (needs n_other > m_other)")

def girth_only(V, edges, cap=64):
    adj = [[] for _ in range(V)]
    for e, (u, v) in enumerate(edges): adj[u].append((v, e)); adj[v].append((u, e))
    best = cap
    for r in range(V):
        depth = {r: 0}; pe = {r: -1}; order = [r]
        for x in order:
            if 2 * depth[x] + 1 >= best: break
            for y, e in adj[x]:
                if e == pe[x]: continue
                if y in depth: best = min(best, depth[x] + depth[y] + 1)
                else: depth[y] = depth[x] + 1; pe[y] = e; order.append(y)
    return best

# ----------------------------------------------------------------------------- exact distance
def compile_c():
    src = os.path.join(HERE, "cluster_search.c")
    subprocess.run([os.environ.get("CC", "cc"), "-O3", "-o", BIN, src], check=True)

def test_vectors(n, other_checks, own_ech):
    """k vectors spanning ker(other_checks) modulo rowspace(own_checks). An x with own_checks.x = 0
    lies in rowspace(other_checks) iff it has even overlap with all of them."""
    b = dict(own_ech); out = []
    for v in nullspace([to_int(r) for r in other_checks], n):
        r = reduce(v, b)
        if r: out.append(v); b[r.bit_length() - 1] = r
    return out

def c_search(n, checks, tests, Wmax, tlimit=0, Wmin=1):
    """cluster_search.c on every root, W = Wmin..Wmax, until a logical is found or the time runs out."""
    fd, path = tempfile.mkstemp(suffix=".txt"); os.close(fd)
    with open(path, "w") as f:
        f.write(f"{n} {len(checks)} {len(tests)} {Wmax}\n")
        for r in checks: f.write(f"{len(r)} " + " ".join(map(str, r)) + "\n")
        for t in tests:
            bs = bits(t); f.write(f"{len(bs)} " + " ".join(map(str, bs)) + "\n")
    o = subprocess.run([BIN, path, str(tlimit), str(Wmin)], stdout=subprocess.PIPE, text=True, check=True).stdout
    os.unlink(path)
    return json.loads(o)

def py_min_logical(n, checks, tests, W):
    """Independent brute force (tiny codes only): all supports of weight <= W."""
    col = [0] * n
    for c, r in enumerate(checks):
        for q in r: col[q] |= 1 << c
    tcol = [sum(((t >> q) & 1) << i for i, t in enumerate(tests)) for q in range(n)]
    for w in range(1, W + 1):
        for s in itertools.combinations(range(n), w):
            a = b = 0
            for q in s: a ^= col[q]; b ^= tcol[q]
            if a == 0 and b: return w
    return None

def sector_distance(n, checks, other, own_ech, Wmax, tlimit=0):
    """Minimum weight of x with checks.x = 0 outside rowspace(other).
    Returns lower and upper bounds: lower = completed_W + 1 (exhaustive), upper = a found logical."""
    tests = test_vectors(n, other, own_ech)
    t0 = time.time()
    o = c_search(n, checks, tests, Wmax, tlimit)
    ub = o["min_logical_weight"]
    if ub is not None:
        x = to_int(o["support"])
        assert all((to_int(r) & x).bit_count() % 2 == 0 for r in checks)
        assert any((t & x).bit_count() & 1 for t in tests) and len(o["support"]) == ub
    exact = ub is not None and not o["timed_out"]
    return {"lower": ub if exact else o["completed_W"] + 1, "found": ub, "exact": exact,
            "nodes": o["nodes"], "seconds": round(time.time() - t0, 1)}

# ----------------------------------------------------------------------------- analysis of one code
def witness(n, kept, t_star, place, checks_int, other_ech):
    """Lightest generator x (level <= t*) and position with place(x, pos) a nontrivial logical."""
    best = None
    for lev, x in kept:
        if lev > t_star: break
        w = x.bit_count()
        if best is not None and w >= best[0]: continue
        for pos, z in place(x):
            assert all((c & z).bit_count() % 2 == 0 for c in checks_int), "cycle does not commute"
            if reduce(z, other_ech): best = (w, pos, bits(z)); break
    return best

def analyse(G, A, B, Wmax=0, tlimit=0, want_witness=True):
    l = G.l; m1, n1 = shape(A); m2, n2 = shape(B)
    n, HX, HZ = lp_code(G, A, B)
    par, ex, ez = css_params(n, HX, HZ)
    assert par["commutation_violations"] == 0
    out = dict(par); out.update({"group": G.name, "l": l, "abelian": G.abelian, "A": A, "B": B,
                                 "design_k": (n1 - m1) * (n2 - m2) * l, "rate": round(par["k"] / n, 4)})
    VA, EA = graph_A(G, A); VB, EB = graph_B(G, B)
    bZ, keptA = short_cycle_bound(VA, EA, m2, n2)       # bounds d_Z
    bX, keptB = short_cycle_bound(VB, EB, m1, n1)       # bounds d_X
    out["Z"] = {"graph": "Gamma_A", "components": components(VA, EA), **bZ}
    out["X"] = {"graph": "Gamma_B", "components": components(VB, EB), **bX}
    if want_witness:
        hx, hz = [to_int(r) for r in HX], [to_int(r) for r in HZ]
        def placeA(x):                                  # x in R^{n1} put in column j2 of Q1
            for j2 in range(n2):
                yield j2, to_int([((e // l) * n2 + j2) * l + e % l for e in bits(x)])
        def placeB(y):                                  # y in R^{n2} put in row j1 of Q1
            for j1 in range(n1):
                yield j1, to_int([(j1 * n2 + e // l) * l + e % l for e in bits(y)])
        wz = witness(n, keptA, bZ["t_star"], placeA, hx, ez)
        wx = witness(n, keptB, bX["t_star"], placeB, hz, ex)
        assert wz is not None and wx is not None, "Theorem 1 violated: no nontrivial short cycle"
        assert wz[0] <= bZ["t_star"] and wx[0] <= bX["t_star"]
        out["Z"]["witness_weight"] = wz[0]; out["X"]["witness_weight"] = wx[0]
    if Wmax:
        out["Z"]["search"] = sector_distance(n, HX, HZ, ez, Wmax, tlimit)
        out["X"]["search"] = sector_distance(n, HZ, HX, ex, Wmax, tlimit)
        for s in "ZX":
            sr = out[s]["search"]
            ub = min(x for x in (sr["found"], out[s].get("witness_weight"), out[s]["t_star"]) if x is not None)
            out[s]["d_lower"] = sr["lower"] if not sr["exact"] else sr["found"]
            out[s]["d_upper"] = ub
            assert out[s]["d_lower"] <= ub, "Theorem 1 violated: exhaustive lower bound exceeds t*"
        out["d_lower"] = min(out["Z"]["d_lower"], out["X"]["d_lower"])
        out["d_upper"] = min(out["Z"]["d_upper"], out["X"]["d_upper"])
    else:
        out["d_upper"] = min(out[s].get("witness_weight", out[s]["t_star"]) for s in "ZX")
    return out

def bouquet(s1, s2): return [[(0, 0), (0, s1)], [(0, 0), (0, s2)]]          # 1 x 2, entries 1 + s
def dipole(a1, a2, a3): return [[(0, 0), (1, 0)], [(0, 0), (1, a1)], [(0, 0), (1, a2)], [(0, 0), (1, a3)]]

def save(key, value):
    d = json.load(open(RESULTS)) if os.path.exists(RESULTS) else {}
    d[key] = value
    json.dump(d, open(RESULTS, "w"), indent=1)

# ----------------------------------------------------------------------------- commands
def cmd_selftest():
    compile_c(); res = {}
    # 1. the merged [[1100,226,8]] code of phase-shift-lab (their H_X uses R(B)^T, i.e. inverted elements)
    G = metacyclic(11, 5, 3)
    A = dipole(7, 18, 50); B = dipole(G.inv[37], G.inv[2], G.inv[26])
    r = analyse(G, A, B, Wmax=8, tlimit=600)
    assert (r["n"], r["k"], r["d_lower"], r["d_upper"]) == (1100, 226, 8, 8), r
    payload = json.load(open(os.path.join(HERE, "..", "phase-shift-lab-nonabelian-lp-1100-226-8",
                                          "lp_z11_z5_1100_226_8.json")))
    n, HX, HZ = lp_code(G, A, B)
    same = lambda H, M: sorted(map(tuple, H)) == sorted(tuple(i for i, v in enumerate(row) if v) for row in M)
    res["phase_shift_lab_1100_226_8"] = {"k": r["k"], "d_Z": [r["Z"]["d_lower"], r["Z"]["d_upper"]],
        "d_X": [r["X"]["d_lower"], r["X"]["d_upper"]], "t_star_Z": r["Z"]["t_star"], "t_star_X": r["X"]["t_star"],
        "girth_A": r["Z"]["girth"], "girth_B": r["X"]["girth"],
        "identical_HX_rows": same(HX, payload["H_X"]), "identical_HZ_rows": same(HZ, payload["H_Z"]),
        "search_seconds": r["Z"]["search"]["seconds"] + r["X"]["search"]["seconds"]}
    # 2. C search against brute force over all supports, on small random LP codes
    rng = random.Random(1); agree = 0
    for trial in range(40):
        G = rng.choice([cyclic(2), cyclic(3), dihedral(3), cyclic(4)])
        A, B = random_matrix(G, rng, 1, 2), random_matrix(G, rng, 1, 2)
        n, HX, HZ = lp_code(G, A, B)
        par, ex, ez = css_params(n, HX, HZ)
        if par["k"] == 0 or n > 20: continue
        for checks, other, own in ((HX, HZ, ez), (HZ, HX, ex)):
            tests = test_vectors(n, other, own)
            a = c_search(n, checks, tests, 4)["min_logical_weight"]
            b = py_min_logical(n, checks, tests, 4)
            assert a == b, (G.name, A, B, a, b)
            agree += 1
    res["c_search_vs_brute_force_sectors_agree"] = agree
    save("selftest", res); print(json.dumps(res, indent=1))

def random_matrix(G, rng, m, n):
    """m x n over F_2[G], every column of weight exactly 2 (two distinct terms)."""
    M = []
    for _ in range(n):
        while True:
            t1 = (rng.randrange(m), rng.randrange(G.l)); t2 = (rng.randrange(m), rng.randrange(G.l))
            if t1 != t2: break
        M.append([t1, t2])
    if 1 + max(i for col in M for i, _ in col) < m: return random_matrix(G, rng, m, n)
    return M

def cmd_theorem_check(trials=400):
    """Falsification test of Theorem 1 on random LP codes with column weight 2 (any shape with n_i > m_i,
    any row weights, small groups, abelian or not): exact d_Z, d_X against t*_A, t*_B."""
    compile_c(); rng = random.Random(20261130); t0 = time.time()
    groups = [cyclic(1), cyclic(2), cyclic(3), cyclic(5), dihedral(3), dihedral(4), dihedral(5),
              abelian2(2, 2), metacyclic(7, 3, 2), sl2(3)]
    done = 0; equalZ = equalX = 0; gap = {}; worst = None
    while done < trials:
        G = rng.choice(groups)
        m1 = rng.choice([1, 1, 2, 3]); n1 = m1 + rng.choice([1, 1, 2, 3])
        m2 = rng.choice([1, 1, 2, 3]); n2 = m2 + rng.choice([1, 1, 2, 3])
        if (n1 * n2 + m1 * m2) * G.l > 400 or min(m1, m2) * G.l < 2: continue
        A, B = random_matrix(G, rng, m1, n1), random_matrix(G, rng, m2, n2)
        r = analyse(G, A, B, Wmax=40, tlimit=20)
        if not (r["Z"]["search"]["exact"] and r["X"]["search"]["exact"]): continue
        assert r["k"] >= r["design_k"] > 0
        dz, dx = r["Z"]["search"]["found"], r["X"]["search"]["found"]
        assert dz <= r["Z"]["witness_weight"] <= r["Z"]["t_star"], r
        assert dx <= r["X"]["witness_weight"] <= r["X"]["t_star"], r
        equalZ += dz == r["Z"]["t_star"]; equalX += dx == r["X"]["t_star"]
        for g in (r["Z"]["t_star"] - dz, r["X"]["t_star"] - dx): gap[g] = gap.get(g, 0) + 1
        done += 1
    res = {"codes": done, "violations": 0, "d_Z_equals_t_star": equalZ, "d_X_equals_t_star": equalX,
           "histogram_t_star_minus_d": {str(k): gap[k] for k in sorted(gap)}, "seed": 20261130,
           "seconds": round(time.time() - t0, 1)}
    save("theorem_check", res); print(json.dumps(res, indent=1))

def best_voltages(G, kind, rng, samples, keep=4):
    """Random search for voltages whose graph has the largest girth, then the largest t* (m/n = 1/2)."""
    cands = {}
    for _ in range(samples):
        if kind == "bouquet":
            v = tuple(sorted(rng.sample(range(1, G.l), 2))); M = bouquet(*v)
        else:
            v = tuple(sorted(rng.sample(range(1, G.l), 3))); M = dipole(*v)
        if v in cands: continue
        V, E = graph_A(G, M)
        if components(V, E) != 1: continue
        cands[v] = girth_only(V, E)
    top = sorted(cands, key=lambda v: -cands[v])[:keep]
    scored = []
    for v in top:
        M = bouquet(*v) if kind == "bouquet" else dipole(*v)
        V, E = graph_A(G, M)
        b, _ = short_cycle_bound(V, E, 1, 2)
        scored.append((b["t_star"], cands[v], v))
    scored.sort(reverse=True)
    return scored

FAMILY = [("cyclic", lambda: cyclic(31)), ("cyclic", lambda: cyclic(63)), ("cyclic", lambda: cyclic(127)),
          ("cyclic", lambda: cyclic(255)),
          ("abelian2", lambda: abelian2(5, 5)), ("abelian2", lambda: abelian2(9, 9)), ("abelian2", lambda: abelian2(15, 15)),
          ("dihedral", lambda: dihedral(7)), ("dihedral", lambda: dihedral(15)), ("dihedral", lambda: dihedral(31)),
          ("dihedral", lambda: dihedral(63)), ("dihedral", lambda: dihedral(127)),
          ("frobenius", lambda: frobenius(7, 3)), ("frobenius", lambda: frobenius(13, 3)),
          ("frobenius", lambda: frobenius(11, 5)), ("frobenius", lambda: frobenius(19, 3)),
          ("frobenius", lambda: frobenius(13, 4)), ("frobenius", lambda: frobenius(17, 4)),
          ("frobenius", lambda: frobenius(31, 5)), ("frobenius", lambda: frobenius(29, 7)),
          ("frobenius", lambda: frobenius(43, 7)),
          ("sl2", lambda: sl2(3)), ("sl2", lambda: sl2(5)), ("sl2", lambda: sl2(7))]

def cmd_scan(kind, samples=300, tlimit=150, only=None):
    compile_c(); rows = []
    for fam, mk in FAMILY:
        if only and fam not in only: continue
        G = mk(); rng = random.Random(f"{G.name}/{kind}")
        if (5 if kind == "bouquet" else 20) * G.l > 7000: continue
        t0 = time.time()
        sc = best_voltages(G, kind, rng, samples)
        if not sc: continue
        mk_M = (lambda v: bouquet(*v)) if kind == "bouquet" else (lambda v: dipole(*v))
        va = sc[0][2]; vb = sc[1][2] if len(sc) > 1 else sc[0][2]
        A = mk_M(va); B = mk_M(tuple(G.inv[x] for x in vb))     # Gamma_B of B^-1 = Gamma_A-type graph of vb
        r = analyse(G, A, B, Wmax=min(sc[0][0], 14), tlimit=tlimit, want_witness=G.l * (5 if kind == "bouquet" else 20) <= 4000)
        row = {"family": fam, "base": kind, "group": G.name, "l": G.l, "abelian": G.abelian, "n": r["n"], "k": r["k"],
               "rate": r["rate"], "max_check_weight": r["max_check_weight"], "voltages_A": va, "voltages_B": vb,
               "girth_A": r["Z"]["girth"], "girth_B": r["X"]["girth"], "t_star_Z": r["Z"]["t_star"],
               "t_star_X": r["X"]["t_star"], "d_Z": [r["Z"]["d_lower"], r["Z"]["d_upper"]],
               "d_X": [r["X"]["d_lower"], r["X"]["d_upper"]], "d_lower": r["d_lower"], "d_upper": r["d_upper"],
               "exact": r["d_lower"] == r["d_upper"], "search_nodes": r["Z"]["search"]["nodes"] + r["X"]["search"]["nodes"],
               "seconds": round(time.time() - t0, 1)}
        rows.append(row); print(json.dumps(row), flush=True)
        save(f"scan_{kind}", {"samples_per_group": samples, "time_limit_per_sector_s": tlimit, "rows": rows})

def cmd_best(kind, samples=300, pairs=30, tlimit=60, only=None):
    """For every group: take the 6 voltage sets with the best (t*, girth), form ordered pairs (A, B) from
    them, compute the distance of each code by exhaustive search (time limit per sector) and keep the
    code with the largest certified lower bound. This is a random search, not an optimum over the family."""
    compile_c(); rows = []; per = 5 if kind == "bouquet" else 20
    mk_M = (lambda v: bouquet(*v)) if kind == "bouquet" else (lambda v: dipole(*v))
    for fam, mk in FAMILY:
        if only and fam not in only: continue
        G = mk(); rng = random.Random(f"{G.name}/{kind}/best"); n = per * G.l
        if n > 7000: continue
        t0 = time.time()
        sc = best_voltages(G, kind, rng, samples, keep=6)
        cand = [(a[2], b[2]) for a in sc for b in sc if a[2] != b[2]]
        rng.shuffle(cand); cand = cand[:max(3, min(pairs, 30000 // n))]
        best = None; hist = {}
        for va, vb in cand:
            A = mk_M(va); B = mk_M(tuple(G.inv[x] for x in vb))
            r = analyse(G, A, B, Wmax=14, tlimit=tlimit, want_witness=False)
            key = f"{r['d_lower']}..{r['d_upper']}" if r["d_lower"] != r["d_upper"] else str(r["d_lower"])
            hist[key] = hist.get(key, 0) + 1
            if best is None or (r["d_lower"], r["d_upper"]) > (best[0]["d_lower"], best[0]["d_upper"]): best = (r, va, vb)
        r, va, vb = best
        row = {"family": fam, "base": kind, "group": G.name, "l": G.l, "abelian": G.abelian, "n": r["n"], "k": r["k"],
               "rate": r["rate"], "max_check_weight": r["max_check_weight"], "voltages_A": va, "voltages_B": vb,
               "girth_A": r["Z"]["girth"], "girth_B": r["X"]["girth"], "t_star_Z": r["Z"]["t_star"],
               "t_star_X": r["X"]["t_star"], "d_Z": [r["Z"]["d_lower"], r["Z"]["d_upper"]],
               "d_X": [r["X"]["d_lower"], r["X"]["d_upper"]], "d_lower": r["d_lower"], "d_upper": r["d_upper"],
               "exact": r["d_lower"] == r["d_upper"], "pairs_tried": len(cand), "d_histogram_over_pairs": hist,
               "seconds": round(time.time() - t0, 1)}
        rows.append(row); print(json.dumps(row), flush=True)
        save(f"best_{kind}", {"voltage_samples_per_group": samples, "max_pairs": pairs,
                              "time_limit_per_sector_s": tlimit, "rows": rows})

def linfit(xs, ys):
    """Least squares y = a + b x; returns a, b, standard error of b, residual sum of squares."""
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx; rss = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys))
    se = math.sqrt(rss / (n - 2) / sxx) if n > 2 else float("nan")
    return a, b, se, rss

def cmd_fit():
    """Fits of the exact distances in best_* against n: d = a + b log2 n, d = a + b sqrt n, and the
    exponent in d = c n^e (log-log). Few points per family, so the errors are large; the proof, not the
    fit, is what excludes sqrt(n)."""
    d = json.load(open(RESULTS)); out = {}
    for kind in ("bouquet", "dipole"):
        rows = [r for r in d.get(f"best_{kind}", {}).get("rows", []) if r["exact"]]
        if kind == "bouquet": rows += d.get("crosscheck_pr1359", {}).get("rows", [])
        groups = {"abelian": [r for r in rows if r["abelian"]], "dihedral": [r for r in rows if r["family"] == "dihedral"],
                  "frobenius": [r for r in rows if r["family"] == "frobenius"], "sl2": [r for r in rows if r["family"] == "sl2"],
                  "nonabelian_all": [r for r in rows if not r["abelian"]]}
        for name, rs in groups.items():
            if len(rs) < 3: continue
            ns = [r["n"] for r in rs]; ds = [r["d_lower"] for r in rs]
            e = {"points": sorted(zip(ns, ds))}
            a, b, se, rss = linfit([math.log2(x) for x in ns], ds)
            e["d_vs_log2n"] = {"slope": round(b, 3), "slope_se": round(se, 3), "rss": round(rss, 3)}
            a, b, se, rss = linfit([math.sqrt(x) for x in ns], ds)
            e["d_vs_sqrtn"] = {"slope": round(b, 4), "slope_se": round(se, 4), "intercept": round(a, 3), "rss": round(rss, 3)}
            a, b, se, rss = linfit([math.log(x) for x in ns], [math.log(y) for y in ds])
            e["loglog_exponent"] = {"e": round(b, 3), "se": round(se, 3)}
            out[f"{kind}/{name}"] = e
    save("fit", out); print(json.dumps(out, indent=1))

def cmd_crosscheck():
    """The three 1 x 2 lifted products of the open pull request 1359 (sefikaozturk), rebuilt from the
    parameters in its description: G = <a, b | a^m = b^l = 1, b a b^-1 = a^r>, LP([1+u1, 1+u2], [1+v1, 1+v2]).
    They are the best codes of this shape we know of; the bound t* is tight on each."""
    compile_c(); rows = []
    for (m, l, r, u, v) in [(18, 6, 7, [(1, 2), (8, 3)], [(14, 1), (1, 1)]),
                            (77, 5, 15, [(53, 1), (10, 2)], [(25, 4), (24, 3)]),
                            (44, 10, 25, [(1, 1), (43, 2)], [(1, 2), (27, 1)])]:
        G = metacyclic(m, l, r); us = [a * l + b for a, b in u]; vs = [a * l + b for a, b in v]
        x = analyse(G, bouquet(*us), bouquet(*vs), Wmax=12, tlimit=120)
        rows.append({"family": "metacyclic (PR 1359)", "base": "bouquet", "group": G.name, "l": G.l, "abelian": False,
                     "n": x["n"], "k": x["k"], "rate": x["rate"], "max_check_weight": x["max_check_weight"],
                     "voltages_A": us, "voltages_B": vs, "girth_A": x["Z"]["girth"], "girth_B": x["X"]["girth"],
                     "t_star_Z": x["Z"]["t_star"], "t_star_X": x["X"]["t_star"],
                     "d_Z": [x["Z"]["d_lower"], x["Z"]["d_upper"]], "d_X": [x["X"]["d_lower"], x["X"]["d_upper"]],
                     "d_lower": x["d_lower"], "d_upper": x["d_upper"], "exact": x["d_lower"] == x["d_upper"]})
        print(json.dumps(rows[-1]), flush=True)
    save("crosscheck_pr1359", {"rows": rows})

def cmd_table():
    d = json.load(open(RESULTS))
    print("| base | group | l | n | k | rate | girth A, B | t* (Z, X) | d (exact) | 3.42 log2 n + 1 | sqrt n |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for key in ("best_bouquet", "crosscheck_pr1359", "best_dipole"):
        for r in d.get(key, {}).get("rows", []):
            dd = str(r["d_lower"]) if r["exact"] else f"{r['d_lower']}..{r['d_upper']}"
            print(f"| {'1x2' if r['base'] == 'bouquet' else '2x4'} | {r['group']} | {r['l']} | {r['n']} | {r['k']} | {r['rate']} | "
                  f"{r['girth_A']}, {r['girth_B']} | {r['t_star_Z']}, {r['t_star_X']} | {dd} | "
                  f"{3.42 * math.log2(r['n']) + 1:.1f} | {math.sqrt(r['n']):.1f} |")

def main():
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "selftest": cmd_selftest()
    elif c == "theorem-check": cmd_theorem_check(int(sys.argv[2]) if len(sys.argv) > 2 else 400)
    elif c == "scan": cmd_scan(sys.argv[2], *(int(x) for x in sys.argv[3:5]), only=sys.argv[5:] or None)
    elif c == "best": cmd_best(sys.argv[2], *(int(x) for x in sys.argv[3:6]), only=sys.argv[6:] or None)
    elif c == "fit": cmd_fit()
    elif c == "crosscheck": cmd_crosscheck()
    elif c == "table": cmd_table()
    else: print(__doc__)

if __name__ == "__main__": main()
