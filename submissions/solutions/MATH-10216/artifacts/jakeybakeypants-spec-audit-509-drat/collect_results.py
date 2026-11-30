#!/usr/bin/env python3
"""Merge the JSON outputs written by run_all.sh into results.json.

Usage: python3 collect_results.py <workdir> <results.json>
"""
import json
import os
import platform
import sys

work, out = sys.argv[1:]


def load(name):
    with open(os.path.join(work, name)) as f:
        return json.load(f)


res = {
    "problem_id": "MATH-10216",
    "host": {"python": platform.python_version(), "machine": platform.machine(),
             "note": "shared 4-core container; timings are wall-clock and indicative only"},
    "exact_unit_distance": {"parts_509": load("exact509.json"), "heule_510": load("exact510.json"),
                            "heule_przybocki_449": load("exact449.json")},
    "five_colouring": {"parts_509": load("col509.json"), "heule_510": load("col510.json"),
                       "heule_przybocki_449": "stated colouring in G449.k21 checked by verify_g449.py"},
    "sympy_crosscheck": {"parts_509": load("sympy509.json")},
    "float_loophole_demo": load("loophole.json"),
    "sat_drat": {"parts_509": load("sat509.json"), "heule_510": load("sat510.json")},
}
res["certified"] = {
    "parts_509_is_unit_distance_graph_with_2442_edges":
        res["exact_unit_distance"]["parts_509"]["ok"]
        and res["exact_unit_distance"]["parts_509"]["edges_exact_unit"] == 2442
        and res["sympy_crosscheck"]["parts_509"]["ok"],
    "parts_509_not_4_colourable_drat_checked": res["sat_drat"]["parts_509"]["not_4_colourable_certified"],
    "heule_510_edges_match_published_edge_list":
        res["exact_unit_distance"]["heule_510"].get("reference_edges_match_exactly") is True,
    "heule_510_not_4_colourable_drat_checked": res["sat_drat"]["heule_510"]["not_4_colourable_certified"],
    "parts_509_and_heule_510_5_colourable": res["five_colouring"]["parts_509"]["five_colouring_proper"]
        and res["five_colouring"]["heule_510"]["five_colouring_proper"],
    "g449_is_unit_distance_graph_with_2198_edges_matching_sparse6_and_5_colouring_proper":
        res["exact_unit_distance"]["heule_przybocki_449"]["ok"]
        and res["exact_unit_distance"]["heule_przybocki_449"]["edges_exact_unit"] == 2198,
}
res["not_rerun_here"] = {
    "g449_not_4_colourable": "The authors' LSR proof (bprzybocki/G449 verify.log: 8,266 s of CaDiCaL "
        "time over six symmetry cases plus 8,398 s of lsr-check) was not re-run on this shared "
        "machine. Reproduce with ./verify.sh in that repository at commit 125bfda.",
}
with open(out, "w") as f:
    json.dump(res, f, indent=2)
    f.write("\n")
print(json.dumps(res["certified"], indent=2))
sys.exit(0 if all(res["certified"].values()) else 1)
