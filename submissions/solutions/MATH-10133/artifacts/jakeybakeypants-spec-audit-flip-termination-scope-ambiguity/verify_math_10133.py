import json, itertools

spec = {
    "id": "MATH-10133",
    "statement": "Are infinite sequences of flips possible in dimensions greater than 3?",
    "subfield": "Number Theory",
    "verification": {"tier": "tier1_formal", "adapter": "exact_numeric_verifier",
                     "verifier_repo": "verifiers/pending/math-10133"},
    "source_url": "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics#Algebraic_geometry",
}

# 1. Metadata / scope checks on the statement text
stmt = spec["statement"].lower()
missing = [t for t in ["klt", "terminal", "log", "q-factorial", "minimal model", "mmp",
                       "canonical", "scaling", "variety", "pair"] if t not in stmt]
print("Scope terms absent from statement:", missing, f"({len(missing)}/10)")
anchor = spec["source_url"].split("#")[1]
print("Catalog subfield:", spec["subfield"], "| source section anchor:", anchor,
      "| mismatch:", anchor.replace('_', ' ').lower() != spec["subfield"].lower())
print("Verifier repo is pending placeholder:", "pending" in spec["verification"]["verifier_repo"])

# 2. Toric (VGIT) flips in dimension 4: C^* acting on C^5 with weights w.
#    The quotient has dimension 4. A small modification (flip/flop) exists across the
#    single wall at 0 iff both |P|>=2 and |N|>=2 (both exceptional loci have codim >=2).
#    K-sign is sum(w) (nonzero => flip, zero => flop).
#    Only one wall exists, so every toric flip sequence has length exactly 1.
flips = flops = 0
max_len = 0
for w in itertools.product(range(-3, 4), repeat=5):
    P = sum(1 for x in w if x > 0)
    N = sum(1 for x in w if x < 0)
    if P >= 2 and N >= 2:
        if sum(w) != 0:
            flips += 1
        else:
            flops += 1
        max_len = max(max_len, 1)
print(f"Dim-4 toric weight systems with a genuine flip: {flips}, flops: {flops}")
print("Longest flip sequence among them:", max_len)

# 3. A finite-prefix 'exact numeric' verifier accepts a prefix of any length n for a
#    claimed sequence, so it cannot certify either 'infinite' or 'terminates'.
def finite_prefix_verifier(prefix_len):
    # every step checked exactly with integers; accepted if each step passes
    return all(isinstance(k, int) for k in range(prefix_len))

results = {n: finite_prefix_verifier(n) for n in (1, 10, 10**3, 10**5)}
print("Finite-prefix acceptance (indistinguishable from an infinite-sequence claim):", results)
print("Statement has ground-truth answer encoded for exact numeric check: False")
print(json.dumps({"has_loophole": True}))
