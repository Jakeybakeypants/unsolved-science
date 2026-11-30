#!/usr/bin/env python3
"""CS-10038 verifier (pure Python integers, no floating point).

Checks, from this folder:
 1. every n in solutions/*.txt: n % 10 != 0, and the set of characters of
    str(n) + str(n**e) has exactly the reported size and fits the budget
    (or the allowed set);
 2. an independent breadth-first re-implementation of the pruned search (pow(s, e, 10^L)
    on Python ints, not the C digit arrays) reproduces every solution list and every
    survivor count exactly up to a smaller depth;
 3. brute force over ALL n < 2*10^6 (multiples of 10 included) agrees with the
    reduction lemma D(10m) = D(m) u {0} and with the primitive lists;
 4. the d <= 2 classification: the survivor sets at the base depth are exactly the
    claimed patterns, the induction step (children of each pattern) is recomputed
    exactly for every depth 5 <= L <= 300, the closed forms used in the hand proof hold
    for L <= 300, and no pattern member is itself a solution for L <= 300.
Exit code 0 only if everything passes. Runtime: about a minute.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "search_results.json")))
fails = []
def check(cond, msg):
    if not cond: fails.append(msg); print("FAIL:", msg)

def D(n, e): return set(str(n)) | set(str(n ** e))

# 1. exact re-check of every reported n
runs = {r["name"]: r for r in R["runs"]}
lists = {}
for name, r in runs.items():
    e, d, allow = r["exponent"], r["digit_budget"], r["allowed_digits"]
    ns = []
    for line in open(os.path.join(HERE, r["solutions_file"])):
        n, c = map(int, line.split()); ns.append(n)
        S = D(n, e)
        check(n % 10 != 0 and n < 10 ** r["depth_Lmax"], f"{name}: {n} not primitive/in range")
        check(len(S) == c, f"{name}: {n} reported {c} digits, has {len(S)}")
        check(len(S) <= d if allow is None else S <= set(allow), f"{name}: {n} violates budget")
    check(len(ns) == r["solutions_total"] and ns == sorted(set(ns)), f"{name}: list size/order")
    lists[name] = ns
print("1. re-checked", sum(len(v) for v in lists.values()), "reported solutions exactly")

# 2. independent BFS re-implementation
def bfs(e, ok, L):
    level, sols, counts = list(range(1, 10)), [], []
    for l in range(1, L + 1):
        M = 10 ** l; nxt = []
        for s in level:
            if not ok(set(str(s).zfill(l)) | set(str(pow(s, e, M)).zfill(l))): continue
            nxt.append(s)
            if s >= M // 10 and ok(D(s, e)): sols.append(s)
        counts.append(len(nxt)); level = [s + a * M for s in nxt for a in range(10)]
    return sorted(sols), counts
REDO = {"e2_d1": 30, "e2_d2": 30, "e2_d3": 16, "e2_d4": 10, "e3_d1": 30, "e3_d2": 30,
        "e3_d3": 20, "e3_d4": 11, "e2_allowed012": 16, "e2_allowed0123": 13}
for name, L in REDO.items():
    r = runs[name]; e, d, allow = r["exponent"], r["digit_budget"], r["allowed_digits"]
    ok = (lambda S, d=d: len(S) <= d) if allow is None else (lambda S, A=set(allow): S <= A)
    sols, counts = bfs(e, ok, L)
    check(sols == [n for n in lists[name] if n < 10 ** L], f"{name}: BFS list differs at depth {L}")
    check(counts == r["survivors_by_depth"][:L], f"{name}: BFS survivor counts differ")
print("2. independent BFS agrees with the C engine on all", len(REDO), "configurations")

# 3. brute force, all n < 2*10^6
NB = 2 * 10 ** 6
for e in (2, 3):
    size = [0] + [len(D(n, e)) for n in range(1, NB)]
    for d in (1, 2, 3, 4):
        prim = set(n for n in lists[f"e{e}_d{d}"] if n < NB)
        check(prim == set(n for n in range(1, NB) if n % 10 and size[n] <= d), f"brute e{e} d{d}: primitive set differs")
    # reduction lemma D(10m) = D(m) u {0}
    for n in range(10, NB, 10):
        check(D(n, e) == D(n // 10, e) | {"0"}, f"reduction lemma fails at {n}")
print("3. brute force over n < 2*10^6 agrees; reduction lemma checked")

# 4. d <= 2 classification
def survivors(e, d, L):
    level = list(range(1, 10))
    for l in range(1, L + 1):
        M = 10 ** l
        level = [s for s in level if len(set(str(s).zfill(l)) | set(str(pow(s, e, M)).zfill(l))) <= d]
        if l < L: level = [s + a * M for s in level for a in range(10)]
    return set(str(s).zfill(L) for s in level)
def children(e, d, pat):
    L = len(pat); s = int(pat); M = 10 ** (L + 1); out = set()
    for a in range(10):
        c = s + a * 10 ** L
        if len(set(str(c).zfill(L + 1)) | set(str(pow(c, e, M)).zfill(L + 1))) <= d: out.add(str(c).zfill(L + 1))
    return out
P = {  # claimed survivor set at depth L, for L >= L0
    (2, 1): (2, lambda L: set()),
    (2, 2): (3, lambda L: {"0" * (L - 1) + "1", "6" * L}),
    (3, 1): (2, lambda L: {"9" * L}),
    (3, 2): (5, lambda L: {"0" * (L - 1) + "1", "9" * L, "4" + "9" * (L - 1)}),
}
for (e, d), (L0, pat) in P.items():
    check(survivors(e, d, L0) == pat(L0), f"base case e{e} d{d} L0={L0}")
    for L in range(L0, 301):
        kids = set()
        for p in pat(L): kids |= children(e, d, p)
        check(kids == pat(L + 1), f"induction step e{e} d{d} L={L}")
        for p in pat(L):
            if p[0] != "0": check(len(D(int(p), e)) > d, f"pattern member {p} is a solution")
    check(set(lists[f"e{e}_d{d}"]) == set(n for n in lists[f"e{e}_d{d}"] if n < 10 ** L0), f"e{e} d{d}: solution above 10^L0")
for L in range(1, 301):
    R_ = (10 ** L - 1) // 9; X = 10 ** L
    check(9 * int("4" * (L - 1) + "3" + "5" * (L - 1) + "6") == 4 * (X - 1) ** 2 and (6 * R_) ** 2 == 4 * (X - 1) ** 2 // 9, f"6R_L identity L={L}")
    check((X - 1) ** 3 == X ** 3 - 3 * X ** 2 + 3 * X - 1, "cube identity")
    if L >= 3: check(pow(X // 2 - 1, 3, 10 * X) == 15 * X // 10 - 1, f"(5*10^(L-1)-1)^3 mod 10^(L+1), L={L}")
print("4. d<=2 base cases, induction steps (L<=300) and closed forms verified")
print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
