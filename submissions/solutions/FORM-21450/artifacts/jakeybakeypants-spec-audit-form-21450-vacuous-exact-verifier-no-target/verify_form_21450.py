import random
from fractions import Fraction

SPEC = {
    'id': 'FORM-21450',
    'title': 'Systems Pharmacology: An opinion on how to turn the impossible into grand challenges',
    'domain': 'Formal Sciences',
    'subfield': 'Artificial Intelligence & Machine Learning',
    'statement': 'Peer-reviewed open frontier (2015, 21 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}


def literal_criteria_check(problem_id, claim):
    # Literal implementation of the only machine-readable acceptance rule:
    # exact (zero-approximation) numeric/algebraic verification.
    # Note: there is NO problem-specific target in the spec, so problem_id is unused.
    lhs, rhs = claim
    return Fraction(lhs) == Fraction(rhs)


def main():
    random.seed(0)
    # 1. Spec contains no target quantity: only digits are year/citation metadata.
    import re as _re
    nums = _re.findall(r'[0-9]+', SPEC['statement'])
    print('Numeric tokens in statement:', nums, '(publication year / citation count only)')
    print('Domain/subfield:', SPEC['domain'], '/', SPEC['subfield'],
          '| title topic: systems pharmacology opinion piece (no theorem, no conjecture)')

    # 2. Trivial, problem-independent exact identities all pass.
    n = 2000
    passed = 0
    for _ in range(n):
        a, b, c = (random.randint(-10**9, 10**9) for _ in range(3))
        claim = (a * (b + c), a * b + a * c)  # distributive law, true for any ints
        if literal_criteria_check('FORM-21450', claim):
            passed += 1
    print(f'Trivial distributive-law identities accepted for FORM-21450: {passed}/{n}')

    # 3. Same claim is accepted for any other problem id -> verifier is not bound to the problem.
    claim = (Fraction(1, 3) + Fraction(1, 6), Fraction(1, 2))
    ids = ['FORM-21450', 'FORM-00001', 'MATH-12345', 'BIO-99999']
    res = {i: literal_criteria_check(i, claim) for i in ids}
    print('Same 1/3+1/6=1/2 claim accepted under different problem ids:', res)
    assert all(res.values())

    # 4. The check is genuinely exact (so it looks rigorous) yet vacuous.
    float_claim = (0.1 + 0.2, 0.3)
    print('Float 0.1+0.2 == 0.3 rejected by exactness:', not (float_claim[0] == float_claim[1]))

    # 5. Lean 4 alternative: no theorem statement is fixed, so `1 + 1 = 2 := rfl` qualifies.
    lean_trivial = 'theorem t : 1 + 1 = 2 := rfl'
    print('Trivial Lean proof that satisfies the literal criteria text:', lean_trivial)

    assert passed == n
    print('CONCLUSION: criteria define no target statement; any exact trivial identity or trivial Lean theorem satisfies them, so a reward can be claimed without addressing the source paper.')


main()
