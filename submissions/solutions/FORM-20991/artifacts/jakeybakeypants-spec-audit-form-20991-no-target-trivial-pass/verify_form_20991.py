from fractions import Fraction as F
import json

spec = {
  "id": "FORM-20991",
  "title": "Quantum Fuzzy Neural Networks: A Review of Foundations, Modeling Routes, and Open Problems",
  "domain": "Formal Sciences",
  "subfield": "Algorithms & Theory of Computation",
  "statement": "Peer-reviewed open frontier (2026, 0 citations) in Computer Science > Algorithms & Theory of Computation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
  "verification": {
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-20991",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local"
  }
}

# 1. Does the spec identify ANY checkable target object?
TARGET_KEYS = {"instance", "target", "bound", "threshold", "function", "input",
               "metric", "claim", "objective", "conjecture", "theorem", "parameters"}
def keys(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from keys(v)
found = sorted(set(keys(spec)) & TARGET_KEYS)
print("target-identifying fields found in spec:", found)
assert found == []
print("verifier_repo is pending placeholder:", spec["verification"]["verifier_repo"])

# 2. Faithful model of the only acceptance rule written in criteria:
#    'exact algebraic/numeric verification with zero approximation'.
def exact_numeric_verifier(payload):
    if payload.get("kind") == "lean_proof":
        return False, "numeric adapter cannot consume a Lean/Coq proof (tier/adapter mismatch)"
    lhs, rhs = payload["lhs"], payload["rhs"]
    return lhs == rhs, "exact equality"

# Three unrelated, trivially true exact claims, none related to quantum fuzzy NNs.
def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
H = [[F(1), F(1)], [F(1), F(-1)]]  # unnormalised Hadamard
trivial = {
  "1+1=2": {"lhs": F(1) + F(1), "rhs": F(2)},
  "min t-norm idempotent on mu=3/7": {"lhs": min(F(3, 7), F(3, 7)), "rhs": F(3, 7)},
  "H'^2 = 2I (exact)": {"lhs": matmul(H, H), "rhs": [[F(2), F(0)], [F(0), F(2)]]},
}
accepted = 0
for name, p in trivial.items():
    ok, why = exact_numeric_verifier(p)
    print(f"payload '{name}': accepted={ok} ({why})")
    accepted += ok
assert accepted == len(trivial)

# 3. A genuine formal (tier1_formal) artifact is rejected by the declared adapter.
ok, why = exact_numeric_verifier({"kind": "lean_proof", "file": "theorem.lean"})
print("Lean proof payload accepted:", ok, "-", why)
assert not ok

# 4. Float approximations are rejected, but this does not help: the problem is
#    the missing target, not the lack of exactness.
print("0.1+0.2==0.3 in floats:", 0.1 + 0.2 == 0.3, "| exact Fractions:", F(1, 10) + F(2, 10) == F(3, 10))

print(json.dumps({"trivial_payloads_accepted": accepted, "of": len(trivial),
                  "target_fields_in_spec": len(found)}))
print("RESULT: every exact-true statement satisfies the written criteria; the spec has no target, so 'solving' FORM-20991 is unfalsifiable and trivially gameable.")
