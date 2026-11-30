#!/usr/bin/env python3
"""Evidence for PHYS-0001.M3 (distance scaling under check weight <= 6 and rate >= 0.15).

  python3 m3_evidence.py selftest   cross-checks of the search (brute force, Python port, pruning on/off)
  python3 m3_evidence.py table      exact distances of the bivariate bicycle codes with n = 72 ... 288
  python3 m3_evidence.py bounds     certified lower bounds for the n = 360 and n = 756 codes
  python3 m3_evidence.py hgp        numeric checks of the lemmas in hgp-weight6-barrier-proof.md
  python3 m3_evidence.py all        everything
Every command merges its part into results.json next to this file.
Options: --jobs J (parallel processes, default 4), --w360 W, --w756 W (largest weight searched; 0 skips
the code; defaults 19 and 20). Cost grows about 4x per unit of W. One run with --w360 21 visited
1,322,148,135 nodes in about 20 minutes on 4 cores and found no logical operator (that would give
d >= 22 for n = 360), but its output was not saved, so results.json only carries W = 19.

Nothing here is random except the test matrices of `selftest` and `hgp`, which use fixed seeds.
The distance search is exhaustive: see cluster_search.c for the argument that it cannot miss a
minimum-weight logical operator. Needs Python 3.10+ and a C compiler (cc).
"""
from __future__ import annotations
import argparse, itertools, json, math, os, random, subprocess, sys, tempfile, time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(tempfile.gettempdir(), "cluster_search_m3")

# (l, m, A, B) with exponents (x, y); polynomials as in Table 3 of arXiv:2308.07915.
BB = {
    "bb72":  (6, 6,   [(3, 0), (0, 1), (0, 2)],   [(0, 3), (1, 0), (2, 0)]),
    "bb90":  (15, 3,  [(9, 0), (0, 1), (0, 2)],   [(0, 0), (2, 0), (7, 0)]),
    "bb108": (9, 6,   [(3, 0), (0, 1), (0, 2)],   [(0, 3), (1, 0), (2, 0)]),
    "bb144": (12, 6,  [(3, 0), (0, 1), (0, 2)],   [(0, 3), (1, 0), (2, 0)]),
    "bb288": (12, 12, [(3, 0), (0, 2), (0, 7)],   [(0, 3), (1, 0), (2, 0)]),
    "bb360": (30, 6,  [(9, 0), (0, 1), (0, 2)],   [(0, 3), (25, 0), (26, 0)]),
    "bb756": (21, 18, [(3, 0), (0, 10), (0, 17)], [(0, 5), (3, 0), (19, 0)]),
}
PUBLISHED = {"bb72": "6", "bb90": "10", "bb108": "10", "bb144": "12", "bb288": "18", "bb360": "<= 24", "bb756": "<= 34"}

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
    piv = []
    for r in rows:
        for col, pr in piv:
            if (r >> col) & 1: r ^= pr
        if r:
            col = (r & -r).bit_length() - 1
            piv = [(c, pr ^ r if (pr >> col) & 1 else pr) for c, pr in piv]
            piv.append((col, r))
    pivots = {c for c, _ in piv}
    out = []
    for free in range(n):
        if free in pivots: continue
        x = 1 << free
        for col, pr in piv:
            if (pr >> free) & 1: x |= 1 << col
        out.append(x)
    return out

def rank(rows): return len(echelon([to_int(r) for r in rows]))

def css_params(n, HX, HZ):
    hx, hz = [to_int(r) for r in HX], [to_int(r) for r in HZ]
    viol = sum(1 for a in hx for b in hz if (a & b).bit_count() & 1)
    rx, rz = len(echelon(hx)), len(echelon(hz))
    deg = [0] * n
    for r in HX + HZ:
        for q in r: deg[q] += 1
    return {"n": n, "k": n - rx - rz, "rank_HX": rx, "rank_HZ": rz, "commutation_violations": viol,
            "max_check_weight": max(len(r) for r in HX + HZ), "max_qubit_degree": max(deg)}

def test_vectors(n, other_checks, own_checks):
    """k vectors spanning ker(other_checks) modulo rowspace(own_checks). An x with own_checks.x = 0
    lies in rowspace(other_checks) iff it has even overlap with all of them."""
    b = dict(echelon([to_int(r) for r in own_checks]))
    out = []
    for v in nullspace([to_int(r) for r in other_checks], n):
        r = reduce(v, b)
        if r: out.append(v); b[r.bit_length() - 1] = r
    return out

def brute_min_logical(n, checks, stabs):
    """Exact: lightest x with checks.x = 0 outside rowspace(stabs), by enumerating the whole kernel."""
    ker = nullspace([to_int(r) for r in checks], n); st = echelon([to_int(r) for r in stabs])
    best, x = None, 0
    for i in range(1, 1 << len(ker)):
        x ^= ker[(i & -i).bit_length() - 1]
        w = x.bit_count()
        if (best is None or w < best) and reduce(x, st): best = w
    return best

def brute_classical_distance(H, n):
    """(k, d) of ker H; d = None when k = 0."""
    ker = nullspace([to_int(r) for r in H], n)
    best, x = None, 0
    for i in range(1, 1 << len(ker)):
        x ^= ker[(i & -i).bit_length() - 1]
        w = x.bit_count()
        if best is None or w < best: best = w
    return len(ker), best

# ----------------------------------------------------------------------------- codes
def bb_checks(l, m, A, B):
    """H_X = [A|B], H_Z = [B^T|A^T] as lists of qubit lists. Qubit (block, i, j) -> block*l*m + i*m + j;
    row g of the monomial matrix x^a y^b has its 1 in column g + (a, b)."""
    N = l * m
    idx = lambda i, j: (i % l) * m + (j % m)
    HX, HZ = [], []
    for i in range(l):
        for j in range(m):
            HX.append(sorted([idx(i + a, j + b) for a, b in A] + [N + idx(i + a, j + b) for a, b in B]))
            HZ.append(sorted([idx(i - a, j - b) for a, b in B] + [N + idx(i - a, j - b) for a, b in A]))
    return 2 * N, HX, HZ

def bb_xz_equivalent(l, m, HX, HZ):
    """True if the qubit permutation (L,g) <-> (R,-g) maps the rows of H_X onto the rows of H_Z.
    Then it maps ker H_Z onto ker H_X and rowspace H_X onto rowspace H_Z, so d_X = d_Z."""
    N = l * m
    def pi(q):
        blk, g = divmod(q, N); i, j = divmod(g, m)
        return (1 - blk) * N + ((-i) % l) * m + ((-j) % m)
    return {tuple(sorted(pi(q) for q in r)) for r in HX} == {tuple(r) for r in HZ}

def hgp(H1, n1, H2, n2):
    """Hypergraph product. H_X = [H1 (x) I_n2 | I_m1 (x) H2^T], H_Z = [I_n1 (x) H2 | H1^T (x) I_m2]."""
    m1, m2 = len(H1), len(H2)
    a = lambda i, j: i * n2 + j                 # first block: (bit of code 1, bit of code 2)
    b = lambda i, j: n1 * n2 + i * m2 + j       # second block: (check of code 1, check of code 2)
    col2 = [[r for r in range(m2) if j in H2[r]] for j in range(n2)]
    col1 = [[r for r in range(m1) if j in H1[r]] for j in range(n1)]
    HX = [sorted([a(q, j) for q in H1[i]] + [b(i, r) for r in col2[j]]) for i in range(m1) for j in range(n2)]
    HZ = [sorted([a(i, q) for q in H2[r]] + [b(c, r) for c in col1[i]]) for i in range(n1) for r in range(m2)]
    return n1 * n2 + m1 * m2, HX, HZ

# ----------------------------------------------------------------------------- the search
def compile_c():
    src = os.path.join(HERE, "cluster_search.c")
    subprocess.run([os.environ.get("CC", "cc"), "-O3", "-o", BIN, src], check=True)

def write_problem(path, n, checks, tests, W, root, forb, jobs=1, jobid=0, split=-1):
    with open(path, "w") as f:
        f.write(f"{n} {len(checks)} {len(tests)} {W} {root} {len(forb)} {jobs} {jobid} {split}\n")
        for r in checks: f.write(f"{len(r)} " + " ".join(map(str, r)) + "\n")
        for t in tests:
            bs = bits(t); f.write(f"{len(bs)} " + " ".join(map(str, bs)) + "\n")
        f.write(" ".join(map(str, forb)) + "\n")

def c_search(n, checks, tests, W, root, forb, jobs=1, split=-1, cover=1):
    procs = []
    for j in range(jobs):
        fd, p = tempfile.mkstemp(suffix=".txt"); os.close(fd)
        write_problem(p, n, checks, tests, W, root, forb, jobs, j, split)
        procs.append((p, subprocess.Popen([BIN, p, "0", str(cover)], stdout=subprocess.PIPE, text=True)))
    outs = []
    for p, pr in procs:
        o, _ = pr.communicate(); os.unlink(p)
        if pr.returncode != 0: raise RuntimeError("cluster_search failed")
        outs.append(json.loads(o))
    return outs

def py_search(n, checks, tests, W, root, forb, cover=True):
    """Line-by-line Python port of cluster_search.c (same tree, so the same counts)."""
    sys.setrecursionlimit(10000)
    qc = [[] for _ in range(n)]
    for c, r in enumerate(checks):
        for q in r: qc[q].append(c)
    maxq = max(len(x) for x in qc)
    inY = [False] * n; fb = [0] * n; synd = [False] * len(checks); unsat = set(); stack = []
    for q in forb: fb[q] += 1
    st = {"nodes": 0, "zero": 0, "logicals": 0, "best": None}
    def toggle(q):
        for c in qc[q]:
            synd[c] = not synd[c]
            (unsat.add if synd[c] else unsat.discard)(c)
    def rec():
        st["nodes"] += 1
        if not unsat:
            st["zero"] += 1
            x = to_int(stack)
            if any((x & t).bit_count() & 1 for t in tests):
                st["logicals"] += 1
                if st["best"] is None or len(stack) < st["best"]: st["best"] = len(stack)
            return
        if len(stack) >= W or len(unsat) > maxq * (W - len(stack)): return
        bc, bn, dead, cov = -1, 1 << 30, False, {}
        for c in unsat:
            a = 0
            for q in checks[c]:
                if not inY[q] and not fb[q]: a += 1; cov[q] = cov.get(q, 0) + 1
            if a == 0: dead = True
            if a < bn or (a == bn and c < bc): bn, bc = a, c
        if dead: return
        if cover:
            hist = [0] * (maxq + 1)
            for v in cov.values(): hist[v] += 1
            need, r = len(unsat), 0
            for v in range(maxq, 0, -1):
                if need <= 0: break
                take = min((need + v - 1) // v, hist[v]); r += take; need -= take * v
            if need > 0 or r > W - len(stack): return
        tried = []
        for q in checks[bc]:
            if inY[q] or fb[q]: continue
            inY[q] = True; stack.append(q); toggle(q)
            rec()
            toggle(q); stack.pop(); inY[q] = False
            fb[q] += 1; tried.append(q)
        for q in tried: fb[q] -= 1
    inY[root] = True; stack.append(root); toggle(root); rec()
    return st

def check_support(n, checks, tests, supp):
    x = to_int(supp)
    return len(set(supp)) == len(supp) and all((x & to_int(r)).bit_count() % 2 == 0 for r in checks) \
        and any((x & t).bit_count() & 1 for t in tests)

def sector(n, checks, stabs, W, roots, jobs=1, split=-1):
    """Search one sector (x with checks.x = 0, x outside rowspace(stabs)) up to weight W.
    roots: list of (root, excluded qubits). Returns a summary; min_weight None means none exists."""
    tests = test_vectors(n, stabs, checks)
    t0 = time.time(); nodes = zero = logicals = 0; best = None; supp = None
    for i, (root, forb) in enumerate(roots):
        for o in c_search(n, checks, tests, W, root, forb, jobs if i == 0 else 1, split if i == 0 else -1):
            nodes += o["nodes"]; zero += o["zero_syndrome_supports"]; logicals += o["logicals_found"]
            if o["min_logical_weight"] is not None and (best is None or o["min_logical_weight"] < best):
                best, supp = o["min_logical_weight"], o["support"]
    if supp is not None: assert check_support(n, checks, tests, supp) and len(supp) == best
    return {"W": W, "min_weight": best, "support": supp, "nodes": nodes, "zero_syndrome_supports": zero,
            "logicals_found": logicals, "seconds": round(time.time() - t0, 1)}

def bb_roots(n):
    """Roots for a bivariate bicycle code. Translations of Z_l x Z_m permute the qubits inside the L block
    (0 .. n/2-1) and inside the R block and map checks to checks. So a minimum-weight logical with a qubit
    in L has a translate through qubit 0, and one supported on R only has a translate through qubit n/2
    that avoids L. Two rooted searches cover every case."""
    return [(0, []), (n // 2, list(range(n // 2)))]

def all_roots(n):
    """No symmetry assumed: root r, with the roots already tried excluded."""
    return [(r, list(range(r))) for r in range(n)]

# ----------------------------------------------------------------------------- commands
def cmd_selftest():
    rng = random.Random(20261130); out = {"brute_force_vs_search": [], "python_port_vs_c": [], "pruning_on_vs_off": []}
    # 1. small BB codes: full kernel enumeration vs search with the two symmetric roots and with all roots
    small = [(3, 3, [(1, 0), (2, 1), (1, 2)], [(1, 2), (2, 0), (2, 1)]), (4, 3, [(3, 2), (2, 0), (2, 1)], [(0, 2), (2, 1), (3, 0)]),
             (5, 3, [(2, 0), (3, 2), (0, 1)], [(0, 0), (4, 1), (4, 2)]), (6, 2, [(4, 1), (0, 0), (2, 1)], [(3, 1), (4, 1), (5, 1)]),
             (7, 2, [(5, 0), (1, 1), (0, 0)], [(6, 0), (3, 0), (5, 1)]), (6, 3, [(5, 0), (1, 0), (0, 0)], [(0, 0), (0, 2), (1, 2)]),
             (6, 3, [(3, 0), (0, 1), (0, 2)], [(0, 0), (1, 0), (2, 0)])]
    for l, m, A, B in small:
        n, HX, HZ = bb_checks(l, m, A, B); p = css_params(n, HX, HZ)
        assert p["commutation_violations"] == 0
        assert p["k"] > 0
        for name, ch, stb in (("X", HZ, HX), ("Z", HX, HZ)):
            exact = brute_min_logical(n, ch, stb)
            a = sector(n, ch, stb, exact, bb_roots(n))["min_weight"]; b = sector(n, ch, stb, exact, all_roots(n))["min_weight"]
            below = sector(n, ch, stb, exact - 1, all_roots(n))["min_weight"]
            assert a == b == exact and below is None, (l, m, name, exact, a, b, below)
            out["brute_force_vs_search"].append({"code": f"BB l={l} m={m} n={n} k={p['k']}", "sector": name, "exact": exact, "search": a})
    # 2. random hypergraph products (no symmetry): full enumeration vs all-roots search
    done = 0
    while done < 30:
        n1, m1, n2, m2 = rng.randint(2, 4), rng.randint(1, 3), rng.randint(2, 4), rng.randint(1, 3)
        H1 = [sorted(rng.sample(range(n1), rng.randint(1, n1))) for _ in range(m1)]
        H2 = [sorted(rng.sample(range(n2), rng.randint(1, n2))) for _ in range(m2)]
        n, HX, HZ = hgp(H1, n1, H2, n2); p = css_params(n, HX, HZ)
        if p["k"] == 0 or n > 24: continue
        for name, ch, stb in (("X", HZ, HX), ("Z", HX, HZ)):
            exact = brute_min_logical(n, ch, stb); a = sector(n, ch, stb, n, all_roots(n))["min_weight"]
            assert a == exact, (H1, H2, name, exact, a)
        done += 1
    out["random_hgp_codes_checked"] = done
    # 3. Python port vs C (identical node counts), and covering bound on vs off (identical findings)
    for name, W in (("bb72", 5), ("bb72", 6), ("bb90", 9), ("bb108", 9), ("bb144", 10)):
        n, HX, HZ = bb_checks(*BB[name]); tests = test_vectors(n, HX, HZ)
        for root, forb in bb_roots(n):
            c = c_search(n, HZ, tests, W, root, forb)[0]; py = py_search(n, HZ, tests, W, root, forb)
            assert (c["nodes"], c["zero_syndrome_supports"], c["logicals_found"], c["min_logical_weight"]) == (py["nodes"], py["zero"], py["logicals"], py["best"])
            out["python_port_vs_c"].append({"code": name, "W": W, "root": root, "nodes": c["nodes"], "match": True})
    for name, W in (("bb72", 6), ("bb90", 10), ("bb108", 10), ("bb144", 12), ("bb288", 15)):
        n, HX, HZ = bb_checks(*BB[name]); tests = test_vectors(n, HX, HZ)
        for root, forb in bb_roots(n):
            on = c_search(n, HZ, tests, W, root, forb, cover=1)[0]; off = c_search(n, HZ, tests, W, root, forb, cover=0)[0]
            key = lambda o: (o["zero_syndrome_supports"], o["logicals_found"], o["min_logical_weight"])
            assert key(on) == key(off)
            out["pruning_on_vs_off"].append({"code": name, "W": W, "root": root, "nodes_on": on["nodes"], "nodes_off": off["nodes"],
                                             "zero_syndrome_supports": on["zero_syndrome_supports"], "logicals_found": on["logicals_found"]})
    return out

def bb_entry(name, Ws, jobs, sectors="XZ"):
    l, m, A, B = BB[name]; n, HX, HZ = bb_checks(l, m, A, B); p = css_params(n, HX, HZ)
    assert p["commutation_violations"] == 0 and p["max_check_weight"] == 6
    eq = bb_xz_equivalent(l, m, HX, HZ)
    e = {"code": name, "l": l, "m": m, "A_exponents_xy": A, "B_exponents_xy": B, **p, "rate": round(p["k"] / n, 4),
         "meets_rate_0.15": p["k"] / n >= 0.15, "sqrt_n": round(math.sqrt(n), 3), "published_distance": PUBLISHED[name],
         "x_z_sectors_permutation_equivalent": eq, "sectors_searched": sectors, "runs": []}
    if sectors != "XZ": assert eq
    lower, upper = 0, None
    for W in Ws:
        res = {}
        for s in sectors:
            res[s] = sector(n, HZ, HX, W, bb_roots(n), jobs, 4) if s == "X" else sector(n, HX, HZ, W, bb_roots(n), jobs, 4)
        e["runs"].append({"W": W, **{s: res[s] for s in sectors}})
        found = [res[s]["min_weight"] for s in sectors if res[s]["min_weight"] is not None]
        if found: upper = min(found) if upper is None else min(upper, *found)
        if not found: lower = max(lower, W + 1)
        print(name, "W", W, {s: (res[s]["min_weight"], res[s]["nodes"], res[s]["seconds"]) for s in sectors}, file=sys.stderr, flush=True)
    e["certified_distance_lower_bound"] = lower
    e["distance_upper_bound_found_here"] = upper
    e["distance_exact"] = upper if upper is not None and upper == lower else None
    d = e["distance_exact"]
    e["d_over_sqrt_n"] = round(d / math.sqrt(n), 3) if d else None
    e["lower_bound_over_sqrt_n"] = round(lower / math.sqrt(n), 3)
    return e

def cmd_table(jobs):
    plan = {"bb72": [5, 6], "bb90": [9, 10], "bb108": [9, 10], "bb144": [11, 12], "bb288": [17, 18]}
    return [bb_entry(name, Ws, jobs) for name, Ws in plan.items()]

def cmd_bounds(jobs, w360, w756):
    out = []
    if w756: out.append(bb_entry("bb756", [w756], jobs, "X"))
    if w360: out.append(bb_entry("bb360", [w360], jobs, "X"))
    return out

# ----------------------------------------------------------------------------- hypergraph product checks
def weights(H, n):
    R = max((len(r) for r in H), default=0)
    C = max((sum(1 for r in H if j in r) for j in range(n)), default=0)
    return R, C

def transpose(H, n): return [[i for i, r in enumerate(H) if j in r] for j in range(n)]

def peel(H, n):
    """One peeling step of Lemma 3 on a full-rank H with d >= 3: drop every weight-1 column and its row."""
    deg = [sum(1 for r in H if j in r) for j in range(n)]
    S = [j for j in range(n) if deg[j] == 1]
    P = {i for i, r in enumerate(H) if any(j in S for j in r)}
    keep = [j for j in range(n) if j not in S]; new = {j: t for t, j in enumerate(keep)}
    return [[new[j] for j in r] for i, r in enumerate(H) if i not in P], len(keep), len(S)

def cmd_hgp():
    rng = random.Random(1130); out = {}
    # constants used in the theorem, in exact arithmetic
    def g(R, a): return a / (R * (1 - a) - 1)
    def T(R, a):
        t, cap = 0, Fraction(R - 1, R + 1); seq = [a]
        while a <= cap: a = g(R, a); t += 1; seq.append(a)
        return t, seq
    T3, s3 = T(3, Fraction(35, 100)); T4, s4 = T(4, Fraction(52, 100))
    phi = lambda a, b: a * b / (1 + (1 - a) * (1 - b))
    D0 = 2 * 4 ** T3
    bound = phi(Fraction(35, 100), Fraction(52, 100)) + Fraction(1, D0 + 1)
    assert T3 == 3 and T4 == 2 and D0 == 128 and 2 * 4 ** T4 <= D0 and bound < Fraction(15, 100)
    assert Fraction(15, 100) / Fraction(35, 100) > Fraction(35, 100) and Fraction(1, D0 + 1) < Fraction(15, 100)
    out["constants"] = {"T(R=3, a*=0.35)": T3, "iterates_R3": [str(x) for x in s3], "T(R=4, a*=0.52)": T4, "iterates_R4": [str(x) for x in s4],
                        "D0": D0, "Phi(0.35,0.52)+1/129": str(bound), "as_float": float(bound), "below_0.15": True}
    out["rate_caps_for_comparison"] = {"Phi(1/3,1/3)": str(phi(Fraction(1, 3), Fraction(1, 3))), "Phi(1/3,1/2)": str(phi(Fraction(1, 3), Fraction(1, 2))),
                                       "Phi(1/2,1/2)": str(phi(Fraction(1, 2), Fraction(1, 2)))}
    # Lemmas 1-4 on random small classical codes (exact distances by enumeration)
    cnt = {"lemma1": 0, "lemma2": 0, "lemma3a": 0, "lemma3b": 0, "lemma4": 0}
    for trial in range(60000):
        n = rng.randint(2, 11); m = rng.randint(1, 8); R = rng.choice([1, 2, 3, 3, 4, 4, 5])
        mode = rng.random()
        if mode < 0.5:   # bounded column weight too
            C = rng.choice([1, 2, 2, 3]); H = [[] for _ in range(m)]
            for j in range(n):
                for i in rng.sample(range(m), min(m, rng.randint(1, C))):
                    if len(H[i]) < R: H[i].append(j)
            H = [sorted(r) for r in H if r]
        else:
            H = [sorted(rng.sample(range(n), min(n, rng.randint(1, R)))) for _ in range(m)]
        if not H: continue
        Rw, Cw = weights(H, n); k, d = brute_classical_distance(H, n)
        if k == 0: continue
        if Rw <= 2: assert k * d <= n; cnt["lemma1"] += 1
        if Cw <= 1: assert d <= 2; cnt["lemma2"] += 1
        if Cw <= 2:
            a = k / n
            assert d <= max(2 / a, 2 * math.log(n) / math.log(1 + a / 2) + 3); cnt["lemma4"] += 1
        if d >= 3 and Rw >= 1:
            assert Fraction(k, n) <= Fraction(Rw - 1, Rw + 1); cnt["lemma3a"] += 1
            # full-rank row subset, then one peeling step
            b, rows = {}, []
            for r in H:
                v = to_int(r)
                while v:
                    h = v.bit_length() - 1
                    if h in b: v ^= b[h]
                    else: b[h] = v; rows.append(r); break
            H2, n2, s = peel(rows, n)
            if s:
                k2, d2 = brute_classical_distance(H2, n2) if H2 else (n2, 1)
                assert k2 == k and n2 == n - s and d <= (1 + Cw) * d2 and d2 <= d
                assert n2 <= Rw * (n - k) - n     # hence rate k/n2 >= a / (R(1-a) - 1)
                cnt["lemma3b"] += 1
    out["random_classical_codes_checked"] = cnt
    # hypergraph product facts used: N, K, check weights, and the distance upper bounds
    checked = 0
    while checked < 400:
        n1, m1, n2, m2 = rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4)
        H1 = [sorted(rng.sample(range(n1), rng.randint(1, n1))) for _ in range(m1)]
        H2 = [sorted(rng.sample(range(n2), rng.randint(1, n2))) for _ in range(m2)]
        N, HX, HZ = hgp(H1, n1, H2, n2)
        if N > 22: continue
        p = css_params(N, HX, HZ); assert p["commutation_violations"] == 0
        k1, d1 = brute_classical_distance(H1, n1); k2, d2 = brute_classical_distance(H2, n2)
        k1t, d1t = brute_classical_distance(transpose(H1, n1), m1); k2t, d2t = brute_classical_distance(transpose(H2, n2), m2)
        assert p["k"] == k1 * k2 + k1t * k2t
        (R1, C1), (R2, C2) = weights(H1, n1), weights(H2, n2)
        assert max(len(r) for r in HX) == R1 + C2 and max(len(r) for r in HZ) == C1 + R2
        if p["k"]:
            dz = brute_min_logical(N, HX, HZ); dx = brute_min_logical(N, HZ, HX)
            D = min(v for v in (dx, dz) if v is not None)
            cands = ([d1, d2] if k1 and k2 else []) + ([d1t, d2t] if k1t and k2t else [])
            assert D <= min(cands)
            assert D == min(cands)    # the Tillich-Zemor value; only the upper bound is used in the proof
        checked += 1
    out["random_hypergraph_products_checked"] = checked
    # two members of the weight-6, rate >= 0.15 hypergraph product family with small distance:
    # cycle codes of 4-regular graphs (bits = edges, checks = vertices)
    ex = []
    for gname, edges, nv in (("K5", list(itertools.combinations(range(5), 2)), 5),
                             ("K4,4", [(i, 4 + j) for i in range(4) for j in range(4)], 8)):
        H = [[e for e, (u, v) in enumerate(edges) if x in (u, v)] for x in range(nv)]
        k, d = brute_classical_distance(H, len(edges))
        N, HX, HZ = hgp(H, len(edges), H, len(edges)); p = css_params(N, HX, HZ)
        W = d
        dx = sector(N, HZ, HX, W, all_roots(N))["min_weight"]; dz = sector(N, HX, HZ, W, all_roots(N))["min_weight"]
        lx = sector(N, HZ, HX, W - 1, all_roots(N))["min_weight"]; lz = sector(N, HX, HZ, W - 1, all_roots(N))["min_weight"]
        assert lx is None and lz is None and min(dx, dz) == d
        ex.append({"graph": gname, "classical": f"[{len(edges)},{k},{d}]", "hgp": f"[[{N},{p['k']},{d}]]", "max_check_weight": p["max_check_weight"],
                   "rate": round(p["k"] / N, 4), "distance_equals_girth": True})
    out["weight6_hgp_examples"] = ex
    return out

def save(key, value):
    """Merge one stage into results.json (each stage can be rerun by itself)."""
    path = os.path.join(HERE, "results.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    if key == "bb_lower_bounds":      # keyed by code, so one code can be redone without the other
        old = {e["code"]: e for e in res.get(key, [])}
        old.update({e["code"]: e for e in value})
        value = [old[c] for c in sorted(old)]
    res[key] = value
    with open(path, "w") as f: json.dump(res, f, indent=1); f.write("\n")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["selftest", "table", "bounds", "hgp", "all"])
    ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--w360", type=int, default=19); ap.add_argument("--w756", type=int, default=20)
    a = ap.parse_args(); compile_c()
    if a.cmd in ("selftest", "all"): save("selftest", cmd_selftest()); print("selftest ok", file=sys.stderr, flush=True)
    if a.cmd in ("hgp", "all"): save("hgp_checks", cmd_hgp()); print("hgp checks ok", file=sys.stderr, flush=True)
    if a.cmd in ("table", "all"): save("bb_exact", cmd_table(a.jobs))
    if a.cmd in ("bounds", "all"): save("bb_lower_bounds", cmd_bounds(a.jobs, a.w360, a.w756))

if __name__ == "__main__":
    main()
