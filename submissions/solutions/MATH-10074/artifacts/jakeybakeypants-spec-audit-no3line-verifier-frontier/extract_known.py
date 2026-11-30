#!/usr/bin/env python3
"""Pick one coded configuration per grid size from a downloaded copy of
Flammenkamp's `all_known_solutions` and write known_solutions.json.
For each n the configuration with the highest symmetry sign present is
taken (first one listed in that class), so the choice is deterministic.
Every chosen configuration is checked with verify_no3 (hashing and brute
force) before it is written.
Usage: extract_known.py PATH_TO_all_known_solutions OUT.json
"""
import hashlib
import json
import sys

import verify_no3

RANK = {s: i for i, s in enumerate(".:/-ocx+*")}
NAMES = {".": "iden", ":": "rot2", "/": "dia1", "-": "ort1", "o": "rot4",
         "c": "rct4", "x": "dia2", "+": "ort2", "*": "full"}


def main(path, out):
    raw = open(path, "rb").read()
    best = {}
    count = {}
    for line in raw.decode("ascii").split():
        n = (len(line) - 1) // 2
        count[n] = count.get(n, 0) + 1
        if n not in best or RANK[line[0]] > RANK[best[n][0]]:
            best[n] = line
    sols = []
    for n in sorted(best):
        code = best[n]
        nn, pts = verify_no3.decode_flammenkamp(code)
        ok, msg, _ = verify_no3.check(nn, [list(p) for p in pts])
        bok, _ = verify_no3.check_brute(nn, pts)
        assert nn == n and ok and bok, (n, msg)
        sols.append({"n": n, "points": 2 * n, "symmetry": NAMES[code[0]],
                     "code": code, "configurations_in_database": count[n]})
    doc = {
        "source": "https://wwwhomes.uni-bielefeld.de/achim/no3in/download/all_known_solutions",
        "source_note": "Achim Flammenkamp's database of known no-three-in-line configurations; "
                       "the file's Last-Modified header was 2026-10-28 22:06:18 GMT when "
                       "downloaded on 2026-11-30.",
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "source_bytes": len(raw),
        "source_configurations": sum(count.values()),
        "format": "code = symmetry sign, then the two marked columns of every row, top row "
                  "first, in the alphabet of verify_no3.ALPHABET; point = (column, row), 0-based",
        "selection": "one configuration per n: highest symmetry class present, first listed",
        "solutions": sols,
    }
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    print("wrote", len(sols), "solutions; n missing below 79:",
          [n for n in range(2, 79) if n not in best])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
