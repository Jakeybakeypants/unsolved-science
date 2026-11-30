#!/usr/bin/env python3
"""Audit of the lower-bound colourings published at github.com/marijnheule/vdWaerden
(directory certificates/), the repository linked from the Wikipedia table.

File W_<r>_<k>_<x>.cert is a string over a,b,c,...; it is read as a colouring of
{1..len} with r colours.  For each file the script
  1. checks with vdw_verify (bitset method) that no colour contains a k-term AP;
  2. if so, tests whether one more integer can be added at the left or right end
     (any colour); an extended colouring is fully re-verified before it is reported.
Nothing is assumed about how the files were made.  Output: JSON list with, per file,
the SHA-256 of the file, the length, and the strongest statement W(r,k) > n certified.

Usage: audit_heule.py path/to/vdWaerden/certificates out.json
"""
import glob, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vdw_verify


def end_ok(col, k):
    """col[-1] is new: only APs ending at the last position need checking."""
    n = len(col); c = col[-1]
    d = 1
    while (k - 1) * d <= n - 1:
        j = 1
        while j < k and col[n - 1 - j * d] == c:
            j += 1
        if j == k:
            return False
        d += 1
    return True


def main():
    out = []
    for path in sorted(glob.glob(os.path.join(sys.argv[1], "W_*.cert"))):
        raw = open(path, "rb").read()
        m = re.match(r"W_(\d+)_(\d+)_(\d+)\.cert", os.path.basename(path))
        r, k = int(m.group(1)), int(m.group(2))
        col = [ch - 97 for ch in raw if 97 <= ch <= 122]
        rec = {"file": os.path.basename(path), "sha256_file": hashlib.sha256(raw).hexdigest(),
               "r": r, "k": k, "n": len(col)}
        if not col:
            rec["result"] = "EMPTY FILE"
        elif max(col) >= r:
            rec["result"] = "USES MORE THAN r COLOURS"
        else:
            ok, msg = vdw_verify.verify(r, [k] * r, len(col), col, "bitset")
            if not ok:
                rec["result"] = "FAIL: " + msg
            else:
                rec["result"] = "PASS"
                rec["certified"] = "W(%d,%d) > %d" % (r, k, len(col))
                for side in "LR":
                    base = col[::-1] if side == "L" else col
                    for c in range(r):
                        cand = base + [c]
                        if end_ok(cand, k):
                            full = cand[::-1] if side == "L" else cand
                            if vdw_verify.verify(r, [k] * r, len(full), full, "bitset")[0]:
                                rec["extension"] = {"side": side, "colour": c}
                                rec["certified"] = "W(%d,%d) > %d" % (r, k, len(full))
                                rec["sha256_extended_colouring"] = hashlib.sha256(
                                    "".join(vdw_verify.ALPHABET[x] for x in full).encode()).hexdigest()
                                break
                    if "extension" in rec:
                        break
        print(rec["file"], rec["n"], rec["result"], rec.get("certified", ""), flush=True)
        out.append(rec)
    json.dump(out, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()
