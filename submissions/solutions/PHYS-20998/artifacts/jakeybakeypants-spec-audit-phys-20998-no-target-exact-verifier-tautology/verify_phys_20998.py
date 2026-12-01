from fractions import Fraction
import json

# Verification block of PHYS-20998, copied from the spec.
SPEC_VERIFICATION = {
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/phys-20998",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local",
}
SPEC_STATEMENT = ("Peer-reviewed open frontier (2020, 0 citations) in Physics & Astronomy > "
                  "Quantum Physics & Quantum Information. Ready for anti-loophole formalization, "
                  "benchmarking, or verifiable breakthroughs.")
TITLE = ("Microworld_61. Unsolved Problems of Physics_ 21 Xxxi. Magnetic Tornado-Like VORTEX- "
         "Generator Energy of Motion at All Levels of Matter Organization")


def literal_verifier(claim):
    """The most faithful implementation of the stated criteria: accept any
    claim whose two sides are exactly equal (zero approximation).
    The spec supplies no target quantity, reference value, input schema or
    physical model, so nothing else can be checked."""
    lhs, rhs = claim["lhs"], claim["rhs"]
    if not isinstance(lhs, Fraction) or not isinstance(rhs, Fraction):
        return False  # non-rational input: 'exact' undefined for floats / pi / hbar
    return lhs == rhs


print("=== 1. What the spec fails to define ===")
needed = ["target", "input_schema", "expected", "reference_value", "physical_model", "observable"]
missing = [k for k in needed if k not in SPEC_VERIFICATION]
print("fields needed to bind a check to the problem but absent:", missing)
assert len(missing) == len(needed)
print("statement mentions the vortex/title problem at all?",
      any(w in SPEC_STATEMENT.lower() for w in ("vortex", "tornado", "magnetic")))

print()
print("=== 2. Unrelated / tautological claims all pass 'exact verification' ===")
claims = {
    "A: 1+1 == 2 (unrelated to the paper)": {"lhs": Fraction(1) + Fraction(1), "rhs": Fraction(2)},
    "B: 'vortex energy' E=(1/2) I w^2, I=2,w=3 -> 9": {"lhs": Fraction(1, 2) * 2 * 3**2, "rhs": Fraction(9)},
    "C: 'vortex energy' E=I w^2 (same system), I=2,w=3 -> 18": {"lhs": Fraction(1) * 2 * 3**2, "rhs": Fraction(18)},
}
res = {}
for name, c in claims.items():
    res[name] = literal_verifier(c)
    print(f"{name:60s} accepted={res[name]}")
assert all(res.values())
print("B and C assert different energies (9 vs 18) for the same 'vortex generator',"
      " yet both are 'verified': the verdict is independent of the physics.")

print()
print("=== 3. 'Exact / zero approximation' is representation-dependent ===")
f_ok = (0.1 + 0.2) == 0.3
q_ok = (Fraction(1, 10) + Fraction(2, 10)) == Fraction(3, 10)
print("float  0.1+0.2 == 0.3 :", f_ok)
print("Fraction 1/10+2/10 == 3/10 :", q_ok)
assert (not f_ok) and q_ok
print("Same claim passes or fails depending on numeric type; the spec fixes neither"
      " the type nor a tolerance policy, and physical constants (hbar, pi, mu0)"
      " are irrational so no exact check exists without a self-chosen unit convention.")

print()
print("=== 4. Tier / adapter mismatch ===")
lean_payload = {"lhs": "theorem t : 1 + 1 = 2 := by decide", "rhs": ""}
print("tier requires Lean/Coq proofs, adapter is numeric; Lean payload accepted by"
      " exact_numeric_verifier?", literal_verifier(lean_payload))
print("verifier_repo is a 'pending' path -> no executable verifier exists:",
      "pending" in SPEC_VERIFICATION["verifier_repo"])
print("Title describes a non-quantum-information topic ('Magnetic tornado-like vortex generator,"
      " all levels of matter organization'), filed under Quantum Information;"
      " no mathematically formulated question is extractable.")
print()
print(json.dumps({"vacuous_pass_count": sum(res.values()), "missing_fields": len(missing)}))
