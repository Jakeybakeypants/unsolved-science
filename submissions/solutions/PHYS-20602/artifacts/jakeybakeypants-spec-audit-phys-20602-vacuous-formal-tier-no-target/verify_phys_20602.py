"""Audit PHYS-20602: tier1_formal / exact_numeric_verifier has no formal target.

The source paper (Lancet Global Health 2025, participatory research on climate
and health grand challenges) is a qualitative priority-setting study. The catalog
entry gives no equation, constant, theorem, or dataset. The only acceptance rule
is: 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation'.

Below is a literal implementation of that rule. It is as strict as the text
allows (exact rational arithmetic, no tolerance). It accepts any true identity
under any problem id, because the spec never binds a payload to a target
quantity.
"""
from fractions import Fraction


def exact_numeric_verifier(problem_id, payload):
    """Literal reading of the criteria: every claim must hold exactly.
    Note that nothing in the spec lets us use problem_id."""
    claims = payload.get("claims", [])
    if not claims:
        return False
    for c in claims:
        args = [Fraction(a) for a in c["args"]]
        if c["op"] == "add":
            val = sum(args, Fraction(0))
        elif c["op"] == "mul":
            val = Fraction(1)
            for a in args:
                val *= a
        else:
            return False
        if val != Fraction(c["equals"]):  # zero approximation
            return False
    return True


# 1. Sanity: verifier is genuinely exact (rejects a rounded value).
rounded = {"claims": [{"op": "add", "args": ["1/2", "1/3"], "equals": "0.8333"}]}
print("rounded 0.8333 accepted? ->", exact_numeric_verifier("PHYS-20602", rounded))
assert not exact_numeric_verifier("PHYS-20602", rounded)

# 2. Trivial, domain-irrelevant exact identities are accepted.
trivial = {"claims": [{"op": "add", "args": ["1/2", "1/3"], "equals": "5/6"},
                      {"op": "mul", "args": ["7", "6"], "equals": "42"}]}
# 3. A payload dressed up as 'climate/health' but with no scientific content.
#    '7 grand challenges = 3 + 4' is a true identity that says nothing about the paper.
fake_climate = {"claims": [{"op": "add", "args": ["3", "4"], "equals": "7"}],
                "note": "participatory research identified 7 grand challenges"}

ids = ["PHYS-20602", "CS-0001", "MATH-00001", "BIO-12345", "ARXB-30002"]
acc_trivial = [exact_numeric_verifier(i, trivial) for i in ids]
acc_fake = [exact_numeric_verifier(i, fake_climate) for i in ids]
print("problem ids tested:", ids)
print("trivial payload accepted per id:", acc_trivial)
print("fake-climate payload accepted per id:", acc_fake)
assert all(acc_trivial) and all(acc_fake)

# 4. Count of problem-specific constraints in the spec: statement contains none.
spec_text = ("Peer-reviewed open frontier (2025, 20 citations) in Environmental "
             "Science > Climate Science & Climate Change. Ready for anti-loophole "
             "formalization, benchmarking, or verifiable breakthroughs.")
numeric_tokens = [t for t in spec_text.replace(",", " ").replace("(", " ").split()
                  if t.isdigit()]
print("numeric tokens in statement (year, citation count only):", numeric_tokens)
print("target quantities / equations / theorem statements defined: 0")

print("RESULT: payload acceptance is invariant to problem id and to scientific "
      "content; the formal tier verifies nothing about PHYS-20602.")
