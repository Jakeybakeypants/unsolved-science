from fractions import Fraction


def parse_rational_sum(s):
    # Safe parser: accepts sums of rational literals such as '1/3 + 1/6'.
    # (The earlier failure came from passing such a string straight to Fraction.)
    total = Fraction(0)
    for term in str(s).split('+'):
        total += Fraction(term.strip())
    return total


def exact_numeric_verifier(problem_id, payload):
    # Stand-in for the catalog adapter 'exact_numeric_verifier'.
    # Criteria text: 'exact algebraic/numeric verification with zero approximation'.
    # The only checkable content is an exact rational identity lhs == rhs.
    # Note that problem_id is never used to select a target.
    lhs = parse_rational_sum(payload['lhs'])
    rhs = parse_rational_sum(payload['rhs'])
    return lhs == rhs


def main():
    pid = 'FORM-20343'

    # 1. A trivial identity unrelated to the source paper is accepted.
    trivial = {'lhs': '1/3 + 1/6', 'rhs': '1/2'}
    ok_trivial = exact_numeric_verifier(pid, trivial)
    print('trivial identity 1/3+1/6 == 1/2 accepted for', pid, ':', ok_trivial)

    # 2. The same payload is accepted for any other problem id, so the verifier
    #    is not bound to FORM-20343.
    others = ['FORM-20343', 'FORM-00001', 'CS-0001', 'PHYS-12345']
    accepted = [exact_numeric_verifier(p, trivial) for p in others]
    print('same payload accepted across unrelated problem ids:', dict(zip(others, accepted)))

    # 3. The open question in Blass-Gurevich-Shelah is whether choiceless
    #    polynomial time (CPT) equals PTIME on unordered structures, and whether
    #    some logic captures PTIME. The two possible answers get the same verdict,
    #    because the acceptance function has no input that encodes the claim.
    claim_eq = dict(trivial, claim='CPT = PTIME on unordered structures')
    claim_neq = dict(trivial, claim='CPT != PTIME on unordered structures')
    v_eq = exact_numeric_verifier(pid, claim_eq)
    v_neq = exact_numeric_verifier(pid, claim_neq)
    print('verdict for claim CPT = PTIME :', v_eq)
    print('verdict for claim CPT != PTIME:', v_neq)
    print('verdict independent of the scientific claim:', v_eq == v_neq == True)

    # 4. Count how many distinct accepted payloads a tiny search finds.
    #    Every one is a vacuous rational identity.
    n = 0
    for a in range(1, 30):
        for b in range(1, 30):
            p = {'lhs': '%d/%d + 0' % (a, b), 'rhs': '%d/%d' % (a, b)}
            if exact_numeric_verifier(pid, p):
                n += 1
    print('vacuous accepted payloads found (29x29 grid):', n, 'of', 29 * 29)

    assert ok_trivial and all(accepted) and v_eq and v_neq and n == 29 * 29
    print('RESULT: the exact numeric verifier accepts claim-independent trivial payloads; '
          'no numeric target encodes any open problem of the source paper.')


main()
