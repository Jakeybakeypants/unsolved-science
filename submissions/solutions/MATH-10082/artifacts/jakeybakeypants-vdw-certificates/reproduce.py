#!/usr/bin/env python3
"""One-command re-check of everything shipped in this folder.

  python3 reproduce.py                       # verifier self-test + all certificates (both methods)
  python3 reproduce.py --drat-trim PATH [--cake-lpr PATH]
                                             # additionally re-check the stored DRAT proofs:
                                             # the CNF is regenerated with vdw_cnf.py, its SHA-256
                                             # is compared with results.json, then drat-trim
                                             # (and cake_lpr on the LRAT it emits) must accept.
Exit status 0 only if every check passes.  Python 3.8+ standard library only.
The longer runs (all table entries, W(2,5) = 178, the audit of external colourings) are
reproduced with drat_pipeline.py, audit_heule.py, product_w4_6.py, rabung.py; see their
docstrings and the "how_to_reproduce" field of the submission.
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vdw_cnf      # noqa: E402
import vdw_verify   # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--drat-trim")
    ap.add_argument("--cake-lpr")
    a = ap.parse_args()
    ok = True
    vdw_verify.self_test()
    results = json.load(open(os.path.join(HERE, "results.json")))
    expected = {r["certificate_file"]: r for r in results["records_w2_3_t"] if r.get("certificate_file")}
    for path in sorted(glob.glob(os.path.join(HERE, "certificates", "*.json"))):
        r, ks, n, colours = vdw_verify.load_certificate(path)
        good, msg = vdw_verify.verify(r, ks, n, colours, "both")
        rel = "certificates/" + os.path.basename(path)
        note = ""
        if rel in expected:
            digest = hashlib.sha256("".join(vdw_verify.ALPHABET[c] for c in colours).encode()).hexdigest()
            same = digest == expected[rel]["sha256_colouring"] and n == expected[rel]["certified_n"]
            note = " (matches results.json)" if same else " (DOES NOT MATCH results.json)"
            good = good and same
        print("%s %s: %s%s" % ("PASS" if good else "FAIL", rel, vdw_verify.statement(r, ks, n), note))
        ok = ok and good
    by_file = {e["upper_bound"].get("drat_file_kept"): e for e in results["exact_values"]}
    for path in sorted(glob.glob(os.path.join(HERE, "proofs", "*.drat"))):
        name = os.path.basename(path)
        e = by_file.get(name)
        m = re.match(r"w(\d+)_([\d-]+)_(\d+)\.drat$", name)
        r, ks, N = int(m.group(1)), [int(x) for x in m.group(2).split("-")], int(m.group(3))
        with tempfile.TemporaryDirectory() as tmp:
            cnf = os.path.join(tmp, "f.cnf")
            with open(cnf, "w") as fh:
                vdw_cnf.write(r, ks, N, fh)
            h = hashlib.sha256(open(cnf, "rb").read()).hexdigest()
            hp = hashlib.sha256(open(path, "rb").read()).hexdigest()
            good = e is not None and h == e["upper_bound"]["cnf_sha256"] and hp == e["upper_bound"]["drat_sha256"]
            line = "hashes %s" % ("match" if good else "MISMATCH")
            if a.drat_trim:
                lrat = os.path.join(tmp, "f.lrat")
                out = subprocess.run([a.drat_trim, cnf, path, "-L", lrat], stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT).stdout.decode("utf8", "replace")
                v = "s VERIFIED" in out
                good = good and v
                line += "; drat-trim %s" % ("VERIFIED" if v else "NOT VERIFIED")
                if a.cake_lpr and v:
                    out = subprocess.run([a.cake_lpr, cnf, lrat], stdout=subprocess.PIPE,
                                         stderr=subprocess.STDOUT).stdout.decode("utf8", "replace")
                    v = "s VERIFIED UNSAT" in out
                    good = good and v
                    line += "; cake_lpr %s" % ("VERIFIED UNSAT" if v else "NOT VERIFIED")
            print("%s proofs/%s: w(%d; %s) <= %d, %s" % ("PASS" if good else "FAIL", name, r,
                                                         ",".join(map(str, ks)), N, line))
            ok = ok and good
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
