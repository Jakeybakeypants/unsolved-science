#!/usr/bin/env python3
"""Re-check every configuration in Flammenkamp's database (MATH-10074).

Usage: check_database.py [PATH_TO_all_known_solutions]
Without a path the file is downloaded (24 MB) from
https://wwwhomes.uni-bielefeld.de/achim/no3in/download/all_known_solutions
into ./download/ . The file is only read as text; nothing in it is executed.
Compiles verify_db.c (needs cc), runs it over all lines and writes
database_check.json: counts per grid size and symmetry sign, the grid sizes
present, and the file's sha256. Runtime: about 5 CPU-seconds.
As a second opinion, verify_no3.py re-checks the first and the last
configuration of every (n, symmetry) group.
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request

import verify_no3

URL = "https://wwwhomes.uni-bielefeld.de/achim/no3in/download/all_known_solutions"
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = {".": "iden", ":": "rot2", "/": "dia1", "-": "ort1", "o": "rot4",
         "c": "rct4", "x": "dia2", "+": "ort2", "*": "full"}


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        os.makedirs(os.path.join(HERE, "download"), exist_ok=True)
        path = os.path.join(HERE, "download", "all_known_solutions")
        req = urllib.request.Request(URL, headers={"User-Agent": "no3line-check/1.0"})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
            f.write(r.read())
    raw = open(path, "rb").read()
    exe = os.path.join(HERE, "verify_db")
    subprocess.run(["cc", "-O2", "-o", exe, os.path.join(HERE, "verify_db.c")], check=True)
    p = subprocess.run([exe], input=raw, capture_output=True)
    lines = p.stdout.decode().split("\n")
    per = {}
    total = invalid = None
    for line in lines:
        t = line.split()
        if len(t) == 4 and t[0] == "total":
            total, invalid = int(t[1]), int(t[3])
        elif len(t) == 4:
            per.setdefault(int(t[0]), {})[NAMES[t[1]]] = int(t[2])
    groups = {}
    for code in raw.decode("ascii").split():
        key = (len(code) // 2, code[0])
        g = groups.setdefault(key, [code, code])
        g[1] = code
    spot = spot_ok = 0
    for (n, _), pair in sorted(groups.items()):
        for code in set(pair):
            nn, pts = verify_no3.decode_flammenkamp(code)
            spot += 1
            spot_ok += verify_no3.check(nn, [list(q) for q in pts])[0]
    ns = sorted(per)
    doc = {"source": URL, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
           "configurations": total, "invalid": invalid, "checker_exit_status": p.returncode,
           "python_spot_checks": spot, "python_spot_checks_valid": spot_ok,
           "grid_sizes_present": ns,
           "grid_sizes_absent_below_largest": [n for n in range(2, ns[-1] + 1) if n not in per],
           "valid_configurations_per_n": {str(n): per[n] for n in ns}}
    with open(os.path.join(HERE, "database_check.json"), "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    print("configurations", total, "invalid", invalid, "absent below largest:",
          doc["grid_sizes_absent_below_largest"], "spot checks", spot_ok, "/", spot)
    return 0 if (invalid == 0 and p.returncode == 0 and spot_ok == spot) else 1


if __name__ == "__main__":
    sys.exit(main())
