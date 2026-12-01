import json
from fractions import Fraction

# Spec of PHYS-20596 as published in the catalog (verification block verbatim).
SPEC = {
    "id": "PHYS-20596",
    "title": "PAN-EURASIAN EXPERIMENT (PEEX) PROGRAM: GRAND CHALLENGES IN THE ARCTIC-BOREAL CONTEXT",
    "statement": "Peer-reviewed open frontier (2016, 21 citations) in Earth & Planetary Sciences > Atmospheric Science & Meteorology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/phys-20596",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
}

# 1. Identifiability: which fields would a verifier need in order to define a target?
required_for_a_checkable_problem = [
    "target_quantity", "reference_value", "input_schema",
    "formal_statement", "theorem_name", "observable_definition",
]
flat_keys = set(SPEC.keys()) | set(SPEC["verification"].keys())
missing = [k for k in required_for_a_checkable_problem if k not in flat_keys]
print("Fields needed to define a target:", len(required_for_a_checkable_problem))
print("Fields missing from spec        :", len(missing), missing)
assert len(missing) == len(required_for_a_checkable_problem)

# 2. Faithful implementation of the criteria text: exact, zero-approximation check.
#    The criteria supply no reference value, so the only thing a verifier can check
#    is the internal consistency of the submitted claim.
def exact_numeric_verifier(payload):
    lhs = Fraction(payload["lhs"])
    rhs = Fraction(payload["rhs"])
    return lhs == rhs  # zero approximation

# 3. Vacuous and mutually contradictory submissions all pass.
submissions = {
    "trivial identity 1 == 1": {"lhs": "1", "rhs": "1"},
    "unrelated arithmetic 1/3+1/6 == 1/2": {"lhs": str(Fraction(1, 3) + Fraction(1, 6)), "rhs": "1/2"},
    "'Arctic amplification factor' = 2": {"lhs": "2", "rhs": "2"},
    "'Arctic amplification factor' = 3 (contradicts previous)": {"lhs": "3", "rhs": "3"},
    "'boreal CO2 sink' = 0 GtC/yr": {"lhs": "0", "rhs": "0"},
    "'boreal CO2 sink' = 1/2 GtC/yr (contradicts previous)": {"lhs": "1/2", "rhs": "1/2"},
}
results = {name: exact_numeric_verifier(p) for name, p in submissions.items()}
for name, ok in results.items():
    print(f"  PASS={ok}  {name}")
assert all(results.values())
print("All", len(results), "mutually inconsistent submissions verified; verifier cannot discriminate.")

# 4. Tier/verifier mismatch: PEEX quantities are empirical, and zero-approximation
#    equality is unsatisfiable for them.
# Two ideal-instrument readings of the same quantity (a CO2 mixing ratio in ppm)
# differing only by float rounding.
reading_a = 0.1 + 0.2
reading_b = 0.3
print("Float readings equal exactly? ", reading_a == reading_b, "(diff=%.3e)" % (reading_a - reading_b))
assert reading_a != reading_b
# Realistic measurement noise (deterministic pseudo-noise, no RNG needed).
noise = [(((i * 7919) % 1000) - 500) / 1e6 for i in range(1, 6)]
ref = Fraction(4050, 10)  # 405.0 ppm
exact_hits = sum(1 for n in noise if Fraction(405.0 + n) == ref)
print("Noisy ppm readings exactly equal to the reference:", exact_hits, "of", len(noise))
assert exact_hits == 0
# Conclusion: a genuine empirical claim can never pass an exact check, while a
# vacuous claim always passes it. Only vacuous or self-chosen claims are verifiable.

print(json.dumps({
    "problem": SPEC["id"],
    "missing_target_fields": len(missing),
    "vacuous_passes": sum(results.values()),
    "contradictory_pairs_both_pass": True,
    "empirical_exact_hits": exact_hits,
}))
