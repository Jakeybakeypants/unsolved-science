from fractions import Fraction
import math

SPEC = {
    'id': 'PHYS-20607',
    'title': "Human health and environmental sustainability: the 21st century's grand challenges",
    'statement': 'Peer-reviewed open frontier (2016, 20 citations) in Environmental Science > Climate Science & Climate Change. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'publication_year': 2016,
    'cited_by_count': 20,
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}


def literal_criteria_verifier(problem_id, payload):
    """Implements ONLY what the criteria text says: exact (zero-approximation)
    rational identities. The spec supplies no target quantity, so nothing else
    can be checked. problem_id is accepted but cannot be used."""
    for lhs, rhs in payload['identities']:
        if Fraction(lhs) != Fraction(rhs):
            return False
    return len(payload['identities']) > 0


def main():
    # 1. The statement contains no checkable quantity: the only numbers are
    #    bibliographic metadata (year, citation count).
    digits = []
    cur = ''
    for ch in SPEC['statement']:
        if ch.isdigit():
            cur += ch
        else:
            if cur:
                digits.append(int(cur))
            cur = ''
    if cur:
        digits.append(int(cur))
    print('numbers appearing in statement:', digits)
    assert sorted(digits) == sorted([SPEC['publication_year'], SPEC['cited_by_count']])
    print('-> only publication_year and cited_by_count; no scientific target quantity, bound, dataset, or threshold')

    # 2. Trivial payloads, unrelated to health/climate, satisfy the criteria exactly.
    trivial = {'identities': [('1/3', '2/6'), ('1', '1'), ('2/1', '4/2')]}
    nonsense_pass = literal_criteria_verifier('PHYS-20607', trivial)
    print('trivial exact identities accepted for PHYS-20607:', nonsense_pass)
    assert nonsense_pass

    # 3. Exact arithmetic of a physically meaningless statement also passes.
    #    Sum of 1/2^k for k=1..60 equals 1 - 2^-60 exactly (zero approximation).
    s = sum(Fraction(1, 2 ** k) for k in range(1, 61))
    exact_geo = {'identities': [(str(s), str(1 - Fraction(1, 2 ** 60)))]}
    print('geometric-series identity accepted:', literal_criteria_verifier('PHYS-20607', exact_geo))
    assert literal_criteria_verifier('PHYS-20607', exact_geo)

    # 4. Verdict is invariant to the problem id: the same payload passes for any
    #    problem, so the verifier does not bind a submission to this problem.
    ids = ['PHYS-20607', 'PHYS-00001', 'MATH-12345', 'BIO-99999', 'CS-0001']
    results = [literal_criteria_verifier(i, trivial) for i in ids]
    print('same payload across unrelated problem ids:', dict(zip(ids, results)))
    assert all(results)

    # 5. A payload that contradicts any real climate/health claim cannot fail,
    #    because no claim exists. Only a false arithmetic identity fails, which
    #    is unrelated to the problem.
    bad = {'identities': [('1', '2')]}
    print('false arithmetic identity rejected:', not literal_criteria_verifier('PHYS-20607', bad))
    assert not literal_criteria_verifier('PHYS-20607', bad)

    # 6. Tier/subject mismatch: a formal-proof tier for a policy/health-commentary
    #    topic. Number of free parameters pinned by the spec = 0.
    pinned = 0
    print('spec-pinned formal objects (theorem, equation, dataset, tolerance):', pinned)
    assert pinned == 0
    print('RESULT: tier1_formal/exact_numeric_verifier is vacuous for PHYS-20607; any trivial exact identity passes.')


main()
