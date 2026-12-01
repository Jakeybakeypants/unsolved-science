"""Spec audit repro for FORM-21124.

The catalog entry wraps a 2018 WeBWorK / Open Problem Library tutorial. It contains
no mathematical claim. Its verification block asks for 'Lean 4 / Coq proof OR exact
algebraic/numeric verification with zero approximation'. We model that criterion
faithfully and show:
  (1) the verdict does not depend on the problem, so any trivial true identity passes;
  (2) the source domain (WeBWorK answer checking) is tolerance-based, so the
      'zero approximation' exact verifier cannot reproduce the source's semantics.
"""
import math
import random
from fractions import Fraction

PROBLEM_ID = "FORM-21124"


def exact_numeric_verifier(payload):
    """Literal reading of the criteria: exact equality, zero approximation.
    Note: nothing in the spec binds the payload to a target statement."""
    return Fraction(payload["lhs"]) == Fraction(payload["rhs"])


def webwork_style_compare(student, correct, rel_tol=1e-3):
    """WeBWorK numerical answer checking uses a relative tolerance (default 0.1%)."""
    if correct == 0:
        return abs(student) < 1e-14
    return abs(student - correct) / abs(correct) <= rel_tol


def main():
    # ---- Part 1: problem-independent acceptance ----
    trivial_payloads = [
        {"lhs": "1", "rhs": "1"},
        {"lhs": "2/4", "rhs": "1/2"},
        {"lhs": "0", "rhs": "0"},
    ]
    rng = random.Random(0)
    for _ in range(1000):
        a, b = rng.randint(-10**6, 10**6), rng.randint(-10**6, 10**6)
        trivial_payloads.append({"lhs": str(a + b), "rhs": str(b + a)})
    passed = sum(exact_numeric_verifier(p) for p in trivial_payloads)
    print(f"[1] {PROBLEM_ID}: trivial identities accepted: {passed}/{len(trivial_payloads)}")
    print("    Payloads contain no reference to WeBWorK, OPL, or the source paper;")
    print("    the verifier verdict is identical for any problem id -> vacuous 'solution'.")
    assert passed == len(trivial_payloads)

    # Same payload is 'valid' for an unrelated problem id: the verdict ignores the problem
    other_problem_verdicts = {pid: exact_numeric_verifier({"lhs": "7", "rhs": "7"})
                              for pid in (PROBLEM_ID, "CS-0001", "MATH-0001")}
    print(f"    Verdict for identical payload across problem ids: {other_problem_verdicts}")
    assert len(set(other_problem_verdicts.values())) == 1

    # ---- Part 2: exact vs tolerance semantics mismatch ----
    # Typical OPL-style problem: 'enter sqrt(2)'. WeBWorK accepts 1.4142.
    correct = math.sqrt(2)
    student = 1.4142
    ww = webwork_style_compare(student, correct)
    rel_err = abs(student - correct) / correct
    exact = Fraction("1.4142") ** 2 == 2
    print(f"[2] student=1.4142 vs sqrt(2): rel_err={rel_err:.3e}")
    print(f"    WeBWorK-style (0.1% tol) accepts: {ww}; exact 'zero approximation' accepts: {exact}")
    assert ww and not exact

    # Any rational candidate is rejected exactly for x^2 = 2 (irrationality),
    # while tolerance grading accepts a wrong answer 0.09% off.
    off = correct * 1.0009
    print(f"    answer 0.09% too large accepted by WeBWorK tolerance: {webwork_style_compare(off, correct)}")
    assert webwork_style_compare(off, correct)
    print("RESULT: spec admits vacuous passes and its 'exact' criterion is inconsistent with the"
          " tolerance-based source domain; no concrete target is defined.")


if __name__ == "__main__":
    main()
