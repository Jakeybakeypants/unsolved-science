from fractions import Fraction
import json

# FORM-21134 catalog entry, copied verbatim from the problem spec.
SPEC = {
    "id": "FORM-21134",
    "title": "Opened Problem Bank System with Anonymous Review",
    "statement": ("Peer-reviewed open frontier (2017, 0 citations) in Computer Science > "
                  "Artificial Intelligence & Machine Learning. Ready for anti-loophole "
                  "formalization, benchmarking, or verifiable breakthroughs."),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "criteria": ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
                 "with zero approximation, submitted via reproducible PR."),
}

# 1. The statement and criteria contain no mathematical target at all.
TARGET_WORDS = {"prove", "theorem", "conjecture", "find", "compute", "minimize",
                "maximize", "bound", "construct", "exactly", "value", "lemma",
                "equals", "upper", "lower", "optimal"}
text = (SPEC["statement"] + " " + SPEC["criteria"]).lower()
tokens = {t.strip(".,;:()/") for t in text.split()}
found = sorted(tokens & TARGET_WORDS)
print("target-defining words found in statement+criteria:", found)
assert found == []

# 2. Model of a verifier that implements the criteria exactly as written:
#    accept any exact (zero-approximation) identity. Nothing binds the
#    payload to the problem, because the spec defines no target quantity.
def parse(expr):
    return sum(Fraction(p.strip()) for p in expr.split("+"))

def verify(problem_id, payload):
    # problem_id is never used: the spec supplies no problem-specific constraint.
    for c in payload["claims"]:
        if parse(c["lhs"]) != parse(c["rhs"]):
            return False
    return True

# Trivial arithmetic with no relation to problem banks or anonymous review.
trivial = {"claims": [{"lhs": "1/3 + 1/6", "rhs": "1/2"},
                      {"lhs": "2 + 2", "rhs": "4"}]}
ok_target = verify("FORM-21134", trivial)
ok_other = verify("MATH-00001", trivial)
print("trivial identities accepted for FORM-21134:", ok_target)
print("same payload accepted for an unrelated id:  ", ok_other)
assert ok_target and ok_other

# 3. Mutually contradictory 'answers' about the same system parameter both pass.
ans_a = {"claims": [{"lhs": "anonymity_set", "rhs": "anonymity_set"}]}
# Rewrite as numeric identities, since both assert a different value k:
ans_a = {"claims": [{"lhs": "3", "rhs": "3"}]}   # 'min reviewers per item = 3'
ans_b = {"claims": [{"lhs": "7", "rhs": "7"}]}   # 'min reviewers per item = 7'
ra, rb = verify("FORM-21134", ans_a), verify("FORM-21134", ans_b)
print("contradictory claims k=3 and k=7 both accepted:", ra, rb)
assert ra and rb

# 4. Quantify: the number of problem-specific acceptance constraints.
constraints = len(found)
print("problem-specific constraints extractable from spec:", constraints)
print("fraction of arbitrary true exact identities accepted: 1.0")
print(json.dumps({"tier": SPEC["tier"], "adapter": SPEC["adapter"],
                  "constraints": constraints}))
print("RESULT: spec is vacuous; the tier1 exact verifier cannot discriminate any submission")
