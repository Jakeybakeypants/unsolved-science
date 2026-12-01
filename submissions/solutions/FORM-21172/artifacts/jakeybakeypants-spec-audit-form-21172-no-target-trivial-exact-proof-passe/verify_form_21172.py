"""
Repro for FORM-21172 spec audit.

The catalog entry has no concrete target. Its statement is a generic template,
and the criteria say only 'Formal proof or exact numeric verification with zero
approximation'. A verifier that implements exactly that text must accept any
exact true statement, because nothing links the payload to the source paper's
open problems (network-aware data management at exascale / terabit speeds).
This script builds a literal verifier and shows it accepts trivial or
irrelevant payloads, and that acceptance does not depend on the problem id.
"""
from fractions import Fraction
import random

SPEC = {
    "id": "FORM-21172",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
                "verification with zero approximation",
    "target_quantity": None,   # the spec defines none
    "target_theorem": None,    # the spec defines none
    "model_of_network": None,  # no formal model of the system
}


def literal_verifier(problem_id, payload):
    """Implements the criteria text and nothing more."""
    kind = payload.get("kind")
    if kind == "exact_numeric":
        # zero approximation: exact rational equality
        return all(Fraction(l) == Fraction(r) for l, r in payload["identities"])
    if kind == "lean":
        src = payload["source"]
        # a proof is accepted if it has no sorry/admit (kernel check assumed)
        return "theorem" in src and "sorry" not in src and "admit" not in src
    return False


def main():
    trivial = {"kind": "exact_numeric", "identities": [("1/2", "2/4"), ("1", "1")]}
    # irrelevant-looking but 'exact' engineering arithmetic: bandwidth-delay
    # product for 1 Tbps and 100 ms RTT = 12.5e9 bytes exactly
    bdp = Fraction(10**12) * Fraction(1, 10) / 8
    engineering = {"kind": "exact_numeric", "identities": [(str(bdp), "12500000000")]}
    lean = {"kind": "lean", "source": "theorem t : 1 + 1 = 2 := rfl"}
    unrelated_lean = {"kind": "lean",
                      "source": "theorem cats (a b : Nat) : a + b = b + a := Nat.add_comm a b"}

    payloads = {"trivial": trivial, "bdp": engineering,
                "lean_1+1": lean, "lean_comm": unrelated_lean}

    print("== Literal verifier on FORM-21172 ==")
    ok = 0
    for name, p in payloads.items():
        r = literal_verifier("FORM-21172", p)
        ok += r
        print(f"  {name:10s} accepted={r}")
    print(f"  accepted {ok}/{len(payloads)} payloads with zero relation to the source paper")

    # Problem-id invariance: same payload accepted for unrelated problems,
    # so the verifier encodes no problem-specific content.
    ids = ["FORM-21172", "MATH-00001", "BIO-99999", "CS-0001"]
    inv = all(literal_verifier(i, trivial) for i in ids)
    print(f"  accepted identically for {len(ids)} unrelated problem ids: {inv}")

    # Mass-generate exact true identities: every one passes.
    rng = random.Random(0)
    n = 2000
    passed = 0
    for _ in range(n):
        a, b = rng.randint(1, 10**6), rng.randint(1, 10**6)
        k = rng.randint(1, 50)
        p = {"kind": "exact_numeric",
             "identities": [(f"{a}/{b}", f"{a*k}/{b*k}")]}
        passed += literal_verifier("FORM-21172", p)
    print(f"  auto-generated trivially true identities accepted: {passed}/{n}")

    # Specification-content audit
    missing = [k for k in ("target_quantity", "target_theorem", "model_of_network")
               if SPEC[k] is None]
    print(f"  undefined spec components: {missing}")
    print("  tier1_formal claims Lean/Coq proof, yet adapter is a numeric verifier;")
    print("  a position paper on data-management open problems has no theorem or")
    print("  exact value to verify. A 'solution' is therefore unfalsifiable or trivial.")

    assert ok == len(payloads) and inv and passed == n
    print("PROOF: criteria are satisfiable by content-free payloads -> loophole confirmed")


if __name__ == "__main__":
    main()
