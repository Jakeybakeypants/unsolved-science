#!/usr/bin/env python3
"""4-colourability of a certified edge list -> CNF -> CaDiCaL (DRAT) -> drat-trim.

CNF: variable 4*v + c + 1 means "vertex v gets colour c" (c = 0..3).
  * at-least-one colour per vertex: (x_v0 | x_v1 | x_v2 | x_v3)
  * for every edge (u, v) and colour c: (-x_uc | -x_vc)
A proper 4-colouring gives a satisfying assignment, so UNSAT => not 4-colourable.
(At-most-one clauses are not needed: any model yields a colouring by taking one true colour.)

Variant "sbp" adds three unit clauses fixing the colours of one triangle u,v,w to 0,1,2.
This is sound by colour-permutation symmetry: the three vertices of a triangle get three
distinct colours in any proper colouring, and permuting colour names maps any colouring to
one with those three colours.  The triangle is checked to be one in the edge list.

Each CNF is solved by CaDiCaL writing a DRAT proof (text format), and the proof is checked
by drat-trim against the same CNF file.  The proof file is deleted afterwards unless --keep;
its SHA-256 and size are recorded (CaDiCaL is deterministic for a fixed version, options
and input, so rerunning regenerates the same proof).

Usage: python3 sat_pipeline.py <edges> <name> --cadical PATH --drat-trim PATH [--keep]
       [--variants plain,sbp] [--timeout SECONDS]
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build_cnf(n, edges, units):
    cl = [[4 * v + c + 1 for c in range(4)] for v in range(n)]
    for u, v in edges:
        for c in range(4):
            cl.append([-(4 * u + c + 1), -(4 * v + c + 1)])
    for v, c in units:
        cl.append([4 * v + c + 1])
    return "p cnf %d %d\n" % (4 * n, len(cl)) + "".join(" ".join(map(str, c)) + " 0\n" for c in cl)


def find_triangle(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    for u in sorted(range(n), key=lambda x: (-len(adj[x]), x)):
        for v in sorted(adj[u]):
            common = sorted(adj[u] & adj[v])
            if common:
                return u, v, common[0]
    return None


def run(cmd, timeout):
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p, time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edges")
    ap.add_argument("name")
    ap.add_argument("--cadical", required=True)
    ap.add_argument("--drat-trim", required=True)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--variants", default="sbp,plain")
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--workdir", default=".")
    a = ap.parse_args()

    edges = [tuple(map(int, l.split())) for l in open(a.edges) if l.strip()]
    n = 1 + max(max(e) for e in edges)
    ver = subprocess.run([a.cadical, "--version"], capture_output=True, text=True).stdout.strip()
    out = {"graph": a.name, "vertices": n, "edges": len(edges),
           "edges_sha256": sha256_file(a.edges), "cadical_version": ver, "variants": {}}
    for var in a.variants.split(","):
        units = []
        if var == "sbp":
            tri = find_triangle(n, edges)
            es = set(edges)
            u, v, w = tri
            assert all((min(p, q), max(p, q)) in es for p, q in ((u, v), (u, w), (v, w)))
            units = [(u, 0), (v, 1), (w, 2)]
        cnf = build_cnf(n, edges, units)
        cnf_path = os.path.join(a.workdir, f"{a.name}-{var}.cnf")
        proof = os.path.join(a.workdir, f"{a.name}-{var}.drat")
        with open(cnf_path, "w") as f:
            f.write(cnf)
        r = {"cnf_file": os.path.basename(cnf_path), "cnf_sha256": sha256_file(cnf_path),
             "cnf_vars": 4 * n, "cnf_clauses": int(cnf.split("\n", 1)[0].split()[3])}
        if units:
            r["symmetry_breaking_units"] = [{"vertex": v, "colour": c} for v, c in units]
        try:
            p, ts = run([a.cadical, "--no-binary", "-q", cnf_path, proof], a.timeout)
        except subprocess.TimeoutExpired:
            r["solver_result"] = f"TIMEOUT after {a.timeout}s"
            out["variants"][var] = r
            continue
        status = "UNSAT" if p.returncode == 20 else "SAT" if p.returncode == 10 else f"rc={p.returncode}"
        r.update({"solver": "cadical --no-binary", "solver_result": status,
                  "solver_seconds": round(ts, 2), "proof_bytes": os.path.getsize(proof),
                  "proof_sha256": sha256_file(proof)})
        with open(proof) as f:
            r["proof_lines"] = sum(1 for _ in f)
        if status == "UNSAT":
            try:
                q, tc = run([a.drat_trim, cnf_path, proof, "-t", str(a.timeout)], a.timeout + 60)
                verified = "s VERIFIED" in q.stdout
                r.update({"drat_trim_result": "s VERIFIED" if verified else "NOT VERIFIED",
                          "drat_trim_seconds": round(tc, 2)})
                m = re.search(r"c (\d+) of (\d+) lemmas in core", q.stdout)
                if m:
                    r["drat_trim_core_lemmas"] = int(m.group(1))
                    r["proof_lemmas"] = int(m.group(2))
                m = re.search(r"c (\d+) of (\d+) clauses in core", q.stdout)
                if m:
                    r["drat_trim_core_clauses"] = int(m.group(1))
            except subprocess.TimeoutExpired:
                r["drat_trim_result"] = "TIMEOUT"
        if not a.keep:
            os.remove(proof)
        out["variants"][var] = r
    out["not_4_colourable_certified"] = any(
        v.get("solver_result") == "UNSAT" and v.get("drat_trim_result") == "s VERIFIED"
        for v in out["variants"].values())
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["not_4_colourable_certified"] else 1)


if __name__ == "__main__":
    main()
