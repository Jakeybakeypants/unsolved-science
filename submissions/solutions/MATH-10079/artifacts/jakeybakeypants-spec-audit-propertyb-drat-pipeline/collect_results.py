#!/usr/bin/env python3
"""Merges the certificate reports (certificates/*.json) and the search logs
(search/results/*) into results.json.  Pure bookkeeping: it computes nothing new.
Run from this folder after run_all.sh:  python3 collect_results.py
"""
import glob, hashlib, json, os

here = os.path.dirname(os.path.abspath(__file__))
def load(p): return json.load(open(os.path.join(here, p)))
def lines(p):
    out = []
    for l in open(os.path.join(here, p)):
        l = l.strip()
        if l.startswith("{"): out.append(json.loads(l))
    return out
def sha(p):
    return hashlib.sha256(open(os.path.join(here, p), "rb").read()).hexdigest()

LITERATURE = {
 "values": {"m(1)": 1, "m(2)": 3, "m(3)": 7, "m(4)": 23, "m(5)": "32 <= m(5) <= 51"},
 "sources": [
  {"claim": "sequence 1, 3, 7, 23; '29 <= a(5) <= 51' in the comments (not yet updated to 32)",
   "source": "OEIS A392185 (the id A005468 is a different sequence)", "url": "https://oeis.org/A392185", "checked": "fetched 2026-11-30"},
  {"claim": "m(4) = 23 (lower bound by exhaustive computer search)",
   "source": "P. R. J. Ostergard, On the minimum size of 4-uniform hypergraphs without property B, Discrete Applied Mathematics 163 (2014) 199-204",
   "url": "https://doi.org/10.1016/j.dam.2011.11.035", "checked": "Crossref record fetched; the paper itself was not read"},
  {"claim": "m(4) <= 23 (construction)",
   "source": "P. D. Seymour, A note on a combinatorial problem of Erdos and Hajnal, J. London Math. Soc. s2-8 (1974) 681-682",
   "url": "https://doi.org/10.1112/jlms/s2-8.4.681", "checked": "Crossref record fetched; attribution taken from arXiv:1602.00218; the 23 sets used here are the OEIS file, certified in this folder"},
  {"claim": "m(n) <= 2^(n-1) + n m(n-2) for odd n, hence m(5) <= 16 + 5*7 = 51",
   "source": "H. L. Abbott and D. Hanson, On a combinatorial problem of Erdos, Canadian Mathematical Bulletin 12 (1969) 823-829",
   "url": "https://doi.org/10.4153/CMB-1969-107-X", "checked": "Crossref record fetched; the construction was taken from its description in arXiv:1602.00218 section 2.2 and certified here"},
  {"claim": "m(5) >= 29; table of best known bounds with m(5) <= 51",
   "source": "S. Aglave, V. A. Amarnath, S. Shannigrahi, S. Singh, Improved bounds for uniform hypergraphs without property B, Australasian J. Combin. 76(1) (2020) 73-86",
   "url": "https://arxiv.org/abs/1602.00218", "checked": "arXiv PDF read (sha256 7671fee9d4d64b242d23e81fd1c99688c4e6886a98b5528666c5c9053d5d6dd5)"},
  {"claim": "m(5) >= 32 (Theorem 1); their Table 1 still lists 51 as the upper bound",
   "source": "K. Grill and D. Linzmayer, Improved Lower Bounds for Property B, arXiv:2403.05674v2 (2024)",
   "url": "https://arxiv.org/abs/2403.05674", "checked": "arXiv PDF read (sha256 dda64e0bfda2631755be377ca5eeb5f0b0191f082c21d9cbaf7ecc5b1052fe20); a preprint whose bound comes from numerically evaluated probability estimates; not re-derived here"},
 ],
 "not_verified": [
  "Wikipedia's Property B page could not be opened from this environment (host not reachable).",
  "Whether anything newer than arXiv:2403.05674 improves either bound: one web search and Crossref queries found nothing; Crossref lists a 2026 survey chapter by Grill and Linzmayer (doi 10.1007/978-3-032-18810-6_9) that was not read.",
  "Toft's 1975 paper (even n) was not located in Crossref.",
 ],
}

res = {"problem_id": "MATH-10079", "literature": LITERATURE,
       "tools": {"kissat": "4.0.4, commit 8af8e56f174b778aef3aa45af9f739b2a5f492c2",
                 "drat-trim (and lrat-check)": "commit 2e3b2dc0ecf938addbd779d42877b6ed69d9a985",
                 "cake_lpr": "commit 033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2",
                 "integer programs": "HiGHS through scipy.optimize.milp (scipy 1.18.1)"},
       "inputs": {os.path.basename(p): sha(os.path.relpath(p, here)) for p in sorted(glob.glob(os.path.join(here, "hypergraphs", "*.txt")))},
       "certificates": [load(os.path.relpath(p, here)) for p in sorted(glob.glob(os.path.join(here, "certificates", "*.json")))],
       "record_attempt": {}}
ra = res["record_attempt"]
R = "search/results/"
for key, fn, kind in (("cyclic_exhaust", "cyclic_exhaust.jsonl", "lines"), ("gadget_cover", "gadget_cover.jsonl", "lines"),
                      ("core_cover", "core_cover.jsonl", "lines"), ("orbit_families", "orbit_families.json", "json"),
                      ("exchange", "exchange.jsonl", "lines"), ("cover_search", "cover_search.jsonl", "lines")):
    if os.path.exists(os.path.join(here, R + fn)):
        ra[key] = lines(R + fn) if kind == "lines" else load(R + fn)
# summary, computed from the logs above
def label(d):
    if "core" in d: return f"core_cover {d['core']} w={d['w']} ({d['points']} points)"
    return f"gadget_cover k={d['core_uniformity']} w={d['w']}" + (f" with {len(d['fixed_D'])} fixed disjoint pairs" if d.get("fixed_D") else "")
milp = ra.get("gadget_cover", []) + ra.get("core_cover", [])
orb50 = [x for x in ra.get("orbit_families", []) if x.get("budget_edges") == 50]
cyc50 = [x for x in ra.get("cyclic_exhaust", []) if x.get("max_edges") == 50]
import re
sizes = [int(re.match(r"CERTIFIED: (\d+) edges, 5-uniform", x["incumbent_certify_verdict"]).group(1))
         for x in milp if x.get("incumbent_certify_verdict", "").startswith("CERTIFIED") and "5-uniform" in x["incumbent_certify_verdict"]]
ra["summary"] = {
 "outcome": "No 5-uniform hypergraph with 50 or fewer edges and no proper 2-colouring was found. The verified upper bound stays m(5) <= 51.",
 "smallest_certified_5_uniform_witness_produced_by_any_search": min(sizes + [51]),
 "certified_witnesses_produced_by_the_integer_programs": len(sizes),
 "cyclic": {"v": [min(x["v"] for x in cyc50), max(x["v"] for x in cyc50)], "unions_tested": sum(x["unions_tested"] for x in cyc50),
            "witnesses_with_at_most_50_edges": sum(x["witnesses"] for x in cyc50),
            "note": "complete for every v listed except that for v = 25 the unions containing the 5-edge short orbit (at most 30 edges, below every published lower bound) were not tested"},
 "orbit_families_budget_50": {"groups": len(orb50), "exhausted_without_witness": sum(1 for x in orb50 if x.get("exhausted") and not x.get("witnesses")),
            "witnesses": sum(x.get("witnesses", 0) for x in orb50), "stopped_at_cpu_cap": [x["family"] for x in orb50 if not x.get("exhausted")]},
 "integer_programs": {
   "family_excluded_dual_bound_above_50": [label(x) + f": needs >= {x['family_needs_at_least']}" for x in milp if x.get("family_needs_at_least", 0) > 50],
   "undecided_dual_bound_at_most_50": [label(x) + f": dual bound {x['family_needs_at_least']}, best found {x.get('incumbent_edges')}" for x in milp if x.get("family_needs_at_least", 99) <= 50]},
 "exchange": [{"k_removed": x["k_removed"], "removal_sets": x["removal_sets_tested"], "hits": x["hits"], "undecided": x["undecided_node_cap"]} for x in ra.get("exchange", [])],
 "caveats": [
   "Every exclusion above is about a restricted family (a symmetry group, or the attach-to-a-core shape). None of it is a lower bound on m(5).",
   "The integer-program bounds come from HiGHS (floating-point branch and bound) and the orbit searches from this folder's own C code; neither produces a checked proof. Only the witnesses (the hypergraphs) are certified, by DRAT/LRAT.",
   "The exchange search is complete for k = 2 and 3 only; for k = 4 most removal sets hit the node cap and are undecided.",
   "Unstructured local search (cover_search) does not rediscover the known 51-edge example from a random start, so its failure at 50 edges carries no weight.",
 ],
}
json.dump(res, open(os.path.join(here, "results.json"), "w"), indent=1)
print("certificates:", [c["verdict"] for c in res["certificates"]])
print("search blocks:", {k: (len(v) if isinstance(v, list) else "dict") for k, v in ra.items()})
