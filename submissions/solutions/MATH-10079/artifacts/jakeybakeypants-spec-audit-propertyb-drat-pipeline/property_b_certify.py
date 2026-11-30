#!/usr/bin/env python3
"""Certificate pipeline for "this n-uniform hypergraph has no proper 2-colouring"
(it does not have Property B), which is what an upper bound m(n) <= |E| needs.

Input: an edge list, one edge per line, vertices are non-negative integers
(any separators; "{0, 1, 2}" and "0 1 2" both work; lines starting with # are skipped).

Steps, each recorded in the JSON report:
  1. structure  every edge has exactly n distinct vertices, no edge is repeated,
                the edge count is taken from the parsed set (never from the caller);
  2. cnf        variables = vertices; for each edge one all-positive and one
                all-negative clause (no symmetry breaking, so the CNF is satisfiable
                exactly when a proper 2-colouring exists);
  3. solve      kissat writes a DRAT proof of unsatisfiability;
  4. check      drat-trim checks the DRAT proof and emits LRAT; lrat-check and the
                formally verified cake_lpr check the LRAT proof against the same CNF;
  5. recount    an independent exhaustive count of proper 2-colourings (numpy, no SAT),
                done for <= 26 vertices;
  6. critical   (optional, --critical) each edge is removed in turn and a proper
                2-colouring of the rest is found and re-checked directly, which shows
                the example is edge-minimal and that the encoding can say "colourable".

The verdict is CERTIFIED only when 1, 3 and every available checker in 4 agree, and 5
(when run) finds zero colourings.  Nothing here proves a LOWER bound on m(n).

Tools: set PROPB_TOOLS to the directory made by build_tools.sh.
"""
import argparse, hashlib, itertools, json, os, re, subprocess, sys, tempfile, time


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_edges(path):
    edges = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # the OEIS file has no newline after its last edge; split on closing braces too
            for part in re.split(r"\}", line):
                nums = [int(x) for x in re.findall(r"\d+", part)]
                if nums:
                    edges.append(nums)
    return edges


def check_structure(edges, n):
    """Independent of the SAT side: uniformity, distinct vertices, distinct edges."""
    problems = []
    seen = set()
    for i, e in enumerate(edges):
        if len(e) != n:
            problems.append(f"edge {i} has {len(e)} entries, expected {n}: {e}")
        if len(set(e)) != len(e):
            problems.append(f"edge {i} repeats a vertex: {e}")
        key = frozenset(e)
        if key in seen:
            problems.append(f"edge {i} repeats an earlier edge: {e}")
        seen.add(key)
    verts = sorted(set(v for e in edges for v in e))
    sizes = sorted(set(len(set(e)) for e in edges))
    return {
        "n": n,
        "edge_lines": len(edges),
        "distinct_edges": len(seen),
        "vertices": len(verts),
        "edge_sizes_seen": sizes,
        "degree_min": min(sum(v in e for e in edges) for v in verts) if verts else 0,
        "degree_max": max(sum(v in e for e in edges) for v in verts) if verts else 0,
        "problems": problems,
        "ok": not problems and len(edges) > 0,
    }, verts


def write_cnf(edges, verts, path, comment=""):
    idx = {v: i + 1 for i, v in enumerate(verts)}
    lines = [f"p cnf {len(verts)} {2 * len(edges)}"]
    for e in edges:
        lits = sorted(idx[v] for v in e)
        lines.append(" ".join(str(l) for l in lits) + " 0")
        lines.append(" ".join(str(-l) for l in lits) + " 0")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    return idx


def tool(name):
    base = os.environ.get("PROPB_TOOLS", "")
    rel = {"kissat": "kissat/build/kissat", "drat-trim": "drat-trim/drat-trim",
           "lrat-check": "drat-trim/lrat-check", "cake_lpr": "cake_lpr/cake_lpr"}[name]
    p = os.path.join(base, rel)
    return p if base and os.path.isfile(p) else None


def run(cmd, timeout):
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr, round(time.time() - t, 2)


def solve_kissat(cnf, proof, timeout, seed=0):
    k = tool("kissat")
    if not k:
        return {"available": False}
    args = [k, "-q", "--no-binary", f"--seed={seed}", cnf]
    if proof:
        args.append(proof)
    code, out, err, secs = run(args, timeout)
    res = {"available": True, "exit_code": code, "seconds": secs,
           "answer": {10: "SAT", 20: "UNSAT"}.get(code, "UNKNOWN")}
    if code == 10:
        model = [int(x) for l in out.splitlines() if l.startswith("v ") for x in l[2:].split()]
        res["model"] = [x for x in model if x != 0]
    return res


def count_proper_colourings(edges, verts):
    """Exhaustive, no SAT: number of 2-colourings (with the last vertex fixed to colour 0,
    so each complementary pair is counted once) in which no edge is monochromatic."""
    import numpy as np
    idx = {v: i for i, v in enumerate(verts)}
    nv = len(verts)
    total = 1 << (nv - 1)
    masks = [sum(1 << idx[v] for v in e) for e in edges]
    proper = 0
    step = 1 << 22
    for start in range(0, total, step):
        c = np.arange(start, min(total, start + step), dtype=np.int64)
        ok = np.ones(c.shape, dtype=bool)
        for m in masks:
            a = c & m
            ok &= (a != 0) & (a != m)
        proper += int(ok.sum())
    return proper, total


def proper(edges, colour):
    return all(len({colour[v] for v in e}) == 2 for e in edges)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edges")
    ap.add_argument("--n", type=int, required=True, help="required edge size")
    ap.add_argument("--out", required=True, help="prefix for the .cnf/.drat/.lrat/.json files")
    ap.add_argument("--critical", action="store_true")
    ap.add_argument("--keep-lrat", action="store_true")
    ap.add_argument("--timeout", type=int, default=3600)
    a = ap.parse_args()

    edges = parse_edges(a.edges)
    rep = {"input": os.path.basename(a.edges), "input_sha256": sha256(a.edges)}
    rep["structure"], verts = check_structure(edges, a.n)
    if not rep["structure"]["ok"]:
        rep["verdict"] = "REJECTED: not a simple n-uniform hypergraph"
        json.dump(rep, open(a.out + ".json", "w"), indent=1)
        print(rep["verdict"]); sys.exit(2)
    edges = [sorted(e) for e in edges]
    cnf, drat, lrat = a.out + ".cnf", a.out + ".drat", a.out + ".lrat"
    write_cnf(edges, verts, cnf)
    rep["cnf"] = {"file": os.path.basename(cnf), "sha256": sha256(cnf),
                  "variables": len(verts), "clauses": 2 * len(edges)}

    s = solve_kissat(cnf, drat, a.timeout)
    rep["kissat"] = {k: v for k, v in s.items() if k != "model"}
    checks = {}
    if s.get("answer") == "UNSAT":
        rep["drat"] = {"file": os.path.basename(drat), "sha256": sha256(drat),
                       "bytes": os.path.getsize(drat)}
        dt = tool("drat-trim")
        if dt:
            code, out, err, secs = run([dt, cnf, drat, "-L", lrat, "-t", str(a.timeout)], a.timeout + 60)
            checks["drat-trim"] = {"verified": "s VERIFIED" in out, "seconds": secs}
            lc = tool("lrat-check")
            if lc and os.path.isfile(lrat):
                code, out, err, secs = run([lc, cnf, lrat], a.timeout)
                checks["lrat-check"] = {"verified": "c VERIFIED" in out, "seconds": secs}
            ck = tool("cake_lpr")
            if ck and os.path.isfile(lrat):
                code, out, err, secs = run([ck, cnf, lrat], a.timeout)
                checks["cake_lpr"] = {"verified": "s VERIFIED UNSAT" in out, "seconds": secs}
            if os.path.isfile(lrat):
                rep["lrat"] = {"sha256": sha256(lrat), "bytes": os.path.getsize(lrat),
                               "kept": bool(a.keep_lrat)}
                if not a.keep_lrat:
                    os.remove(lrat)
    elif s.get("answer") == "SAT":
        colour = {v: (verts.index(v) + 1) in s["model"] for v in verts}
        rep["proper_colouring_found"] = {"checked_directly": proper(edges, colour),
                                         "colour_1": [v for v in verts if colour[v]]}
        if os.path.isfile(drat):
            os.remove(drat)
    rep["proof_checks"] = checks

    if len(verts) <= 26:
        t = time.time()
        cnt, total = count_proper_colourings(edges, verts)
        rep["exhaustive_recount"] = {"proper_colourings_up_to_swap": cnt, "colourings_examined": total,
                                     "seconds": round(time.time() - t, 2)}

    if a.critical and s.get("answer") == "UNSAT":
        crit = []
        with tempfile.TemporaryDirectory() as td:
            for i in range(len(edges)):
                rest = edges[:i] + edges[i + 1:]
                c = os.path.join(td, "c.cnf")
                write_cnf(rest, verts, c)
                r = solve_kissat(c, None, a.timeout)
                okc = False
                if r.get("answer") == "SAT":
                    colour = {v: (verts.index(v) + 1) in r["model"] for v in verts}
                    okc = proper(rest, colour) and not proper(edges, colour)
                crit.append(okc)
        rep["edge_critical"] = {"edges_whose_removal_gives_a_checked_proper_colouring": sum(crit),
                                "of": len(edges), "all": all(crit)}

    certified = (rep["structure"]["ok"] and s.get("answer") == "UNSAT" and checks
                 and all(c["verified"] for c in checks.values())
                 and rep.get("exhaustive_recount", {"proper_colourings_up_to_swap": 0})["proper_colourings_up_to_swap"] == 0)
    if certified:
        rep["verdict"] = (f"CERTIFIED: {rep['structure']['distinct_edges']} edges, {a.n}-uniform, "
                          f"{len(verts)} vertices, no proper 2-colouring (so m({a.n}) <= {rep['structure']['distinct_edges']})")
    elif s.get("answer") == "SAT":
        rep["verdict"] = "NOT A WITNESS: the hypergraph is 2-colourable (colouring attached)"
    else:
        rep["verdict"] = "NOT CERTIFIED: no solver answer or no checked proof"
    json.dump(rep, open(a.out + ".json", "w"), indent=1)
    print(rep["verdict"])
    sys.exit(0 if certified else 1)


if __name__ == "__main__":
    main()
