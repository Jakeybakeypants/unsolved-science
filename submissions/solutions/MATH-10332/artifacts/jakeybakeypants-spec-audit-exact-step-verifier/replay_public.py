#!/usr/bin/env python3
"""Replay publicly posted step-function certificates with verify_overlap.py (data only).

Reads the height lists from other people's JSON files as data and feeds them to
this folder's exact verifier.  None of their code is imported or run.  Usage:

    python3 -I replay_public.py <dir with the cloned repositories> > replay_results.json

Expected sub-folders (git clones; the commits used are recorded in the output):
    atrislabs_records, jsamar_erdos-min-overlap-record, willk30_optimization-certificates
"""
import hashlib
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_overlap as V  # noqa: E402

TARGETS = [
    ("atrislabs_records", "1b-erdos-minimum-overlap/construction.json", "values", None),
    ("willk30_optimization-certificates", "c1b-upper/results/C1b_trackB_4704_compact.json", "heights_int", "D"),
    ("willk30_optimization-certificates", "c1b-upper/results/C1b_trackA_18816_record.json", "heights_int", "D"),
    ("jsamar_erdos-min-overlap-record", "c1b_75264/construction.json", "values", "denominator"),
    ("jsamar_erdos-min-overlap-record", "c1b_150528/construction.json", "values", "denominator"),
]


def main(root):
    out = []
    for repo, rel, key, den_key in TARGETS:
        path = os.path.join(root, repo, rel)
        raw = open(path, "rb").read()
        src = json.loads(raw.decode("utf-8"), parse_float=V._no_float)
        data = {"values": src[key]} if den_key is None else {"denominator": src[den_key], "numerators": src[key]}
        commit = subprocess.run(["git", "-C", os.path.join(root, repo), "rev-parse", "HEAD"],
                                capture_output=True, text=True).stdout.strip()
        row = {"repository": repo.replace("_", "/", 1), "commit": commit, "file": rel,
               "file_sha256": hashlib.sha256(raw).hexdigest()}
        try:
            res = V.verify(data)
            lo, hi = V.decimal_bracket(res["bound"])
            row.update({"admissible": True, "n": res["n"], "denominator": res["denominator"],
                        "bound_exact": "%d/%d" % (res["bound"].numerator, res["bound"].denominator),
                        "bound_decimal_floor_25": lo, "bound_decimal_ceil_25": hi,
                        "argmax_shifts_in_cells": res["argmax_shifts_in_cells"], "method": res["method"]})
        except V.Reject as exc:
            row.update({"admissible": False, "reason": str(exc)})
        out.append(row)
        print("%s %s -> %s" % (repo, rel, row.get("bound_decimal_ceil_25", row.get("reason"))), file=sys.stderr)
    json.dump(out, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main(sys.argv[1])
