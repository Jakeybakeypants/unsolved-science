#!/usr/bin/env python3
"""Compare the search output with the OEIS b-files of A136808 and A136809.

usage: python3 compare_oeis.py [b136808.txt b136809.txt]
Fetch them first, e.g. curl -O https://oeis.org/A136808/b136808.txt (and b136809.txt);
without arguments the script tries to download them itself (oeis.org may refuse that client).
Writes oeis_comparison.json (with the SHA-256 of each b-file used). Exit 0 iff all agree.
"""
import hashlib, json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
def load(arg, a):
    if arg: raw = open(arg, "rb").read()
    else: raw = urllib.request.urlopen(f"https://oeis.org/{a}/b{a[1:]}.txt", timeout=60).read()
    terms = [int(l.split()[1]) for l in raw.decode().splitlines() if l.strip() and not l.startswith("#")]
    return terms, hashlib.sha256(raw).hexdigest()
def expand(prim, L):  # all n < 10^L: m*10^j, m primitive (allowed set contains 0), plus 0
    out = {0}
    for m in prim:
        while m < 10 ** L: out.add(m); m *= 10
    return out
def sols(name):
    return [int(l.split()[0]) for l in open(os.path.join(HERE, "solutions", name + ".txt"))]
res, ok = {}, True
args = sys.argv[1:] + [None, None]
for a, name, L, arg in (("A136808", "e2_allowed012", 22, args[0]), ("A136809", "e2_allowed0123", 19, args[1])):
    terms, h = load(arg, a)
    top = max(terms)
    assert top < 10 ** L
    ours = sorted(n for n in expand(sols(name), L) if n <= top)
    same = ours == sorted(terms)
    ok &= same
    res[a] = {"bfile_sha256": h, "bfile_terms": len(terms), "bfile_largest_term": str(top),
              "our_terms_up_to_that": len(ours), "identical": same,
              "only_in_oeis": [str(x) for x in sorted(set(terms) - set(ours))][:20],
              "only_ours": [str(x) for x in sorted(set(ours) - set(terms))][:20]}
# every primitive A136808 term (digits within {0,1,2}) must be in the d<=3 list for e=2
d3 = set(sols("e2_d3")); L3 = 32
t08, _ = load(args[0], "A136808")
miss = [t for t in t08 if t % 10 and t < 10 ** L3 and t not in d3]
res["A136808_primitive_terms_in_e2_d3"] = {"missing": len(miss)}
ok &= not miss
json.dump(res, open(os.path.join(HERE, "oeis_comparison.json"), "w"), indent=1)
print(json.dumps(res, indent=1)); print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
