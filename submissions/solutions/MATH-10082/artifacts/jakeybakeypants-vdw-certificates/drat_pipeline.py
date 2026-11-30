#!/usr/bin/env python3
"""Reproduce exact van der Waerden numbers with machine-checked proofs.

For each target  w(r; k_1..k_r) = N  the pipeline establishes both directions:

  lower bound  w > N-1 : CaDiCaL finds a model of F(r; k; N-1); the model is decoded
                         to a colouring of {1..N-1} and checked by vdw_verify.py
                         (both methods).  The SAT solver is not trusted.
  upper bound  w <= N  : CaDiCaL refutes F(r; k; N) and writes a DRAT proof;
                         drat-trim checks the DRAT proof against the CNF and emits an
                         LRAT proof; the formally verified checker cake_lpr checks the
                         LRAT proof against the same CNF.  The SAT solver is not trusted.

What remains trusted: the encoder vdw_cnf.py (about 40 lines per case, described in its
docstring; the CNF files are reproducible byte for byte and their SHA-256 are recorded),
drat-trim / cake_lpr, and the Python interpreter.

Usage:
  drat_pipeline.py --cadical PATH --drat-trim PATH [--cake-lpr PATH] --workdir DIR
                   --out results.json [--keep-proofs-below BYTES --proofdir DIR]
                   [--timeout SECONDS] [--budget SECONDS] TARGET [TARGET ...]
  TARGET is  r:k1,k2,...:N   e.g.  2:3,3:9   3:3,3,3:27   2:3,5:22
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vdw_cnf       # noqa: E402
import vdw_verify    # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run(cmd, timeout):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return p.returncode, p.stdout.decode("utf8", "replace"), time.time() - t0
    except subprocess.TimeoutExpired:
        return None, "TIMEOUT", time.time() - t0


def target_name(r, ks, n):
    return "w%d_%s_%d" % (r, "-".join(map(str, ks)), n)


def do_target(r, ks, N, a):
    res = {"claim": "w(%d; %s) = %d" % (r, ",".join(map(str, ks)), N), "r": r, "k": ks, "N": N}
    # ---- lower bound: model of F(N-1) ----
    sat_cnf = os.path.join(a.workdir, target_name(r, ks, N - 1) + ".cnf")
    with open(sat_cnf, "w") as fh:
        vdw_cnf.write(r, ks, N - 1, fh)
    rc, out, secs = run([a.cadical, "-q", sat_cnf], a.timeout)
    lower = {"cnf_sha256": sha256(sat_cnf), "solver_seconds": round(secs, 2)}
    if rc == 10:
        true_vars = set()
        for line in out.splitlines():
            if line.startswith("v "):
                true_vars.update(int(x) for x in line[2:].split() if int(x) > 0)
        col = vdw_cnf.model_to_colouring(r, N - 1, true_vars)
        colours = [vdw_verify.ALPHABET.index(c) for c in col]
        ok, msg = vdw_verify.verify(r, ks, N - 1, colours, "both")
        lower.update({"colouring": col, "verifier": "PASS" if ok else "FAIL: " + msg,
                      "certified": "w(%d; %s) > %d" % (r, ",".join(map(str, ks)), N - 1) if ok else None})
    else:
        lower.update({"verifier": "NO MODEL (solver exit %s)" % rc, "certified": None})
    res["lower_bound"] = lower
    os.remove(sat_cnf)
    # ---- upper bound: DRAT + LRAT refutation of F(N) ----
    name = target_name(r, ks, N)
    cnf = os.path.join(a.workdir, name + ".cnf")
    drat = os.path.join(a.workdir, name + ".drat")
    lrat = os.path.join(a.workdir, name + ".lrat")
    with open(cnf, "w") as fh:
        vdw_cnf.write(r, ks, N, fh)
    nv, ncl = open(cnf).read().split("p cnf ")[1].split("\n")[0].split()
    upper = {"cnf_file": name + ".cnf", "cnf_sha256": sha256(cnf), "variables": int(nv), "clauses": int(ncl)}
    rc, out, secs = run([a.cadical, "-q", cnf, drat], a.timeout)
    upper["solver_exit"] = rc
    upper["solver_seconds"] = round(secs, 2)
    verified = False
    if rc == 20:
        upper["drat_bytes"] = os.path.getsize(drat)
        upper["drat_sha256"] = sha256(drat)
        rc2, out2, secs2 = run([a.drat_trim, cnf, drat, "-L", lrat, "-t", str(int(a.timeout))], a.timeout * 2)
        upper["drat_trim"] = "s VERIFIED" if "s VERIFIED" in out2 else "NOT VERIFIED"
        upper["drat_trim_seconds"] = round(secs2, 2)
        verified = upper["drat_trim"] == "s VERIFIED"
        if verified and a.cake_lpr and os.path.exists(lrat):
            upper["lrat_bytes"] = os.path.getsize(lrat)
            upper["lrat_sha256"] = sha256(lrat)
            rc3, out3, secs3 = run([a.cake_lpr, cnf, lrat], a.timeout * 2)
            upper["cake_lpr"] = "s VERIFIED UNSAT" if "s VERIFIED UNSAT" in out3 else "NOT VERIFIED: " + out3.strip()[:200]
            upper["cake_lpr_seconds"] = round(secs3, 2)
            verified = verified and upper["cake_lpr"] == "s VERIFIED UNSAT"
        if verified and a.proofdir and upper["drat_bytes"] <= a.keep_proofs_below:
            os.makedirs(a.proofdir, exist_ok=True)
            shutil.copy(drat, os.path.join(a.proofdir, name + ".drat"))
            upper["drat_file_kept"] = name + ".drat"
    upper["certified"] = "w(%d; %s) <= %d" % (r, ",".join(map(str, ks)), N) if verified else None
    res["upper_bound"] = upper
    for p in (cnf, drat, lrat):
        if os.path.exists(p):
            os.remove(p)
    res["exact_value_reproduced"] = bool(lower.get("certified") and upper.get("certified"))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cadical", required=True)
    ap.add_argument("--drat-trim", required=True)
    ap.add_argument("--cake-lpr", default=None)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--proofdir", default=None)
    ap.add_argument("--keep-proofs-below", type=int, default=0)
    ap.add_argument("--timeout", type=float, default=600)
    ap.add_argument("--budget", type=float, default=1e18, help="stop starting new targets after this many seconds")
    ap.add_argument("targets", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.workdir, exist_ok=True)
    results = []
    if os.path.exists(a.out):
        results = json.load(open(a.out))["results"]
    done = {x["claim"] for x in results}
    t_start = time.time()
    for spec in a.targets:
        if time.time() - t_start > a.budget:
            print('budget exhausted before', spec)
            break
        r, ks, N = spec.split(":")
        r, ks, N = int(r), [int(x) for x in ks.split(",")], int(N)
        if len(ks) == 1:
            ks = ks * r
        claim = "w(%d; %s) = %d" % (r, ",".join(map(str, ks)), N)
        if claim in done:
            continue
        res = do_target(r, ks, N, a)
        results.append(res)
        print("%-28s lower:%s upper:%s (solve %.1fs, proof %s bytes)" % (
            res["claim"], "ok" if res["lower_bound"]["certified"] else "FAILED",
            "ok" if res["upper_bound"]["certified"] else "FAILED",
            res["upper_bound"]["solver_seconds"], res["upper_bound"].get("drat_bytes", "-")), flush=True)
        json.dump({"results": results}, open(a.out, "w"), indent=1)
    return 0 if all(x["exact_value_reproduced"] for x in results) else 1


if __name__ == "__main__":
    sys.exit(main())
