#!/usr/bin/env python3
"""Exact search inside the "attach to a small core" family, which contains the 51-edge
Abbott-Hanson construction.

Family (parameters w and k):  a 5-uniform hypergraph on  W + core vertices, where
  * the core is a k-uniform hypergraph with no proper 2-colouring and m(k) edges
    (k = 3: the Fano plane, 7 edges;  k = 2: a triangle, 3 edges), on its own vertices;
  * G is a set of 5-subsets of W (|W| = w);
  * D is a set of (5-k)-subsets of W ("attachments": pairs for k = 3, triples for k = 2);
  * the edges are G plus  e + d  for every core edge e and every d in D.
  Number of edges: |G| + m(k)|D|.   Abbott-Hanson (n = 5): k = 3, w = 10, |G| = 16, |D| = 5.

Such a hypergraph has no proper 2-colouring exactly when, for EVERY 2-colouring c of W,
some G-edge is monochromatic in c, or some d in D lies inside colour class 1 of c.
(If a colouring of W has no monochromatic G-edge, the core still has a monochromatic edge,
say in colour 1; it extends to a monochromatic edge only through a d coloured all 1.  The
core can be recoloured by swapping colours, so both colours are needed, and "for every c"
covers the colour-0 case through the complementary colouring.)
That is a weighted set cover over the 2^w colourings, solved here as an integer program
(HiGHS through scipy).  A dual bound above 50 proves that this family, for this w and k,
contains nothing with 50 or fewer edges; it says nothing about hypergraphs outside it.

With a fifth argument the attachments D are fixed (for example "0,1;2,3;4,5" = three
disjoint pairs) and only G is optimised: colourings with an all-1 member of D need nothing
from G, every other colouring needs a monochromatic G-edge.  Target for a new record:
|G| <= 50 - m(k)|D|.

Usage: gadget_cover.py w k time_limit_seconds out_prefix [fixed_D]
Writes out_prefix.json and, when an incumbent exists, out_prefix.txt (its edge list).
"""
import itertools, json, sys, time
import numpy as np
from scipy.optimize import milp, linprog, LinearConstraint, Bounds
from scipy.sparse import csr_matrix

w, k, tlim, out = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
fixedD = [tuple(sorted(int(x) for x in d.split(","))) for d in sys.argv[5].split(";")] if len(sys.argv) > 5 else None
core = {3: [sorted({(1 + i) % 7, (2 + i) % 7, (4 + i) % 7}) for i in range(7)],
        2: [[0, 1], [0, 2], [1, 2]]}[k]
C = np.arange(1 << w, dtype=np.int64)
sets, cost, cols = [], [], []
for e in itertools.combinations(range(w), 5):
    s = sum(1 << v for v in e)
    a = C & s
    sets.append(("G", e)); cost.append(1); cols.append(np.nonzero((a == 0) | (a == s))[0])
keep = np.ones(1 << w, dtype=bool)
if fixedD is None:
    for d in itertools.combinations(range(w), 5 - k):
        s = sum(1 << v for v in d)
        sets.append(("D", d)); cost.append(len(core)); cols.append(np.nonzero((C & s) == s)[0])
else:
    assert all(len(d) == 5 - k and max(d) < w for d in fixedD) and len(set(fixedD)) == len(fixedD)
    for d in fixedD:
        s = sum(1 << v for v in d)
        keep &= (C & s) != s
rows = np.concatenate(cols)
colidx = np.concatenate([np.full(len(c), j) for j, c in enumerate(cols)])
Amat = csr_matrix((np.ones(len(rows)), (rows, colidx)), shape=(1 << w, len(sets)))[np.nonzero(keep)[0]]
nrow = Amat.shape[0]
cost = np.array(cost, dtype=float)
rep = {"w": w, "core_uniformity": k, "core_edges": len(core), "fixed_D": fixedD, "colourings": 1 << w, "rows": int(nrow),
       "candidate_G_edges": sum(1 for s in sets if s[0] == "G"),
       "candidate_attachments": sum(1 for s in sets if s[0] == "D"), "time_limit_s": tlim}
t = time.time()
lp = linprog(cost, A_ub=-Amat, b_ub=-np.ones(nrow), bounds=(0, 1), method="highs")
rep["lp_relaxation"] = round(float(lp.fun), 6) if lp.status == 0 else None
rep["lp_seconds"] = round(time.time() - t, 1)
t = time.time()
res = milp(cost, constraints=LinearConstraint(Amat, lb=1), integrality=np.ones(len(sets)),
           bounds=Bounds(0, 1), options={"time_limit": tlim, "disp": False})
rep["milp_seconds"] = round(time.time() - t, 1)
rep["milp_status"] = int(res.status); rep["milp_message"] = str(res.message)
rep["milp_dual_bound"] = None if getattr(res, "mip_dual_bound", None) is None else round(float(res.mip_dual_bound), 6)
if res.x is not None:
    x = np.round(res.x).astype(int)
    G = [list(sets[j][1]) for j in np.nonzero(x)[0] if sets[j][0] == "G"]
    D = [list(sets[j][1]) for j in np.nonzero(x)[0] if sets[j][0] == "D"] if fixedD is None else [list(d) for d in fixedD]
    edges = [sorted(e) for e in G] + [sorted([w + v for v in e] + d) for e in core for d in D]
    rep["incumbent_edges"] = len(edges); rep["incumbent_G"] = len(G); rep["incumbent_D"] = D
    rep["proved_optimal_in_family"] = bool(res.status == 0)
    with open(out + ".txt", "w") as f:
        for e in edges:
            f.write(" ".join(map(str, e)) + "\n")
if rep["milp_dual_bound"] is not None:
    rep["family_needs_at_least"] = int(np.ceil(rep["milp_dual_bound"] - 1e-6)) + (len(core) * len(fixedD) if fixedD else 0)
if rep.get("lp_relaxation") is not None and fixedD:
    rep["lp_plus_attachments"] = round(rep["lp_relaxation"] + len(core) * len(fixedD), 6)
json.dump(rep, open(out + ".json", "w"), indent=1)
print(json.dumps(rep))
