import hashlib
from fractions import Fraction

SPEC = {
    'id': 'SOC-20399',
    'title': 'Tackling grand challenges: reimagining a moral ecology of globalisation',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Operations & Supply Chain Management',
    'statement': 'Peer-reviewed open frontier (2025, 8 citations) in Business & Management \u203a Operations & Supply Chain Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier1_formal',
        'adapter': 'exact_numeric_verifier',
        'verifier_repo': 'verifiers/pending/soc-20399',
        'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    },
}


def exact_numeric_verifier(spec, payload):
    # Faithful minimal model of the published criteria: accept if every
    # submitted exact (rational) identity holds with zero approximation.
    # Nothing in the spec defines a target quantity, so nothing else can be checked.
    for claim in payload['claims']:
        if Fraction(claim['lhs']) != Fraction(claim['rhs']):
            return False
    return len(payload['claims']) > 0


def main():
    print('== SOC-20399 spec audit repro ==')

    # 1. The spec contains no problem-bearing quantity.
    stmt = SPEC['statement']
    digits = [c for c in stmt if c.isdigit()]
    print('Digits in statement:', ''.join(digits), '(only year/citation metadata)')
    print('Mentions globalisation/moral/ecology/supply in statement:',
          any(w in stmt.lower() for w in ['globalis', 'moral', 'ecolog', 'supply chain ']))
    print('verifier_repo is placeholder:', SPEC['verification']['verifier_repo'])

    # 2. Statement is a pure catalog template: identical after swapping metadata.
    def normalise(s, field, sub, year, cites):
        return (s.replace(field, 'F').replace(sub, 'S')
                 .replace('(%s, %s citations)' % (year, cites), '(Y, C)'))
    a = normalise(stmt, 'Business & Management', 'Operations & Supply Chain Management', 2025, 8)
    other = ('Peer-reviewed open frontier (2019, 120 citations) in Quantum Physics \u203a Quantum Information. '
             'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')
    b = normalise(other, 'Quantum Physics', 'Quantum Information', 2019, 120)
    ha = hashlib.sha256(a.encode()).hexdigest()[:16]
    hb = hashlib.sha256(b.encode()).hexdigest()[:16]
    print('Normalised template hash (SOC-20399):', ha)
    print('Normalised template hash (unrelated quantum problem):', hb)
    print('Statements identical modulo metadata:', ha == hb)

    # 3. Reward hacking: unrelated trivial exact facts satisfy the criteria.
    trivial_payloads = [
        {'claims': [{'lhs': '1/2 + 1/3', 'rhs': '5/6'}]} if False else {'claims': [{'lhs': str(Fraction(1, 2) + Fraction(1, 3)), 'rhs': '5/6'}]},
        {'claims': [{'lhs': '2', 'rhs': '2'}]},
        {'claims': [{'lhs': '0.1', 'rhs': '1/10'}]},
        {'claims': [{'lhs': str(sum(Fraction(1, 2 ** k) for k in range(1, 40))),
                     'rhs': str(1 - Fraction(1, 2 ** 39))}]},
    ]
    passed = 0
    for p in trivial_payloads:
        ok = exact_numeric_verifier(SPEC, p)
        passed += ok
        print('Trivial payload accepted:', ok, p['claims'][0])
    print('Accepted %d/%d irrelevant trivial payloads' % (passed, len(trivial_payloads)))

    # 4. A payload for a different problem id is equally accepted: no binding.
    other_spec = dict(SPEC)
    other_spec['id'] = 'MATH-00001'
    same = exact_numeric_verifier(other_spec, trivial_payloads[1])
    print('Same payload accepted under a different problem id:', same)

    # 5. Self-defeating exactness: the inputs are decimals, so no fixed encoding is specified.
    print('float 0.1+0.2 == 0.3 :', 0.1 + 0.2 == 0.3)
    print('Fraction decimal-string 0.1+0.2 == 0.3 :', Fraction('0.1') + Fraction('0.2') == Fraction('0.3'))
    print('Same claim passes or fails depending on encoding; spec does not fix one.')

    assert passed == len(trivial_payloads) and same and ha == hb
    print('PROOF: tier1_formal / exact_numeric_verifier accepts arbitrary trivial exact claims; no formal target exists.')


if __name__ == '__main__':
    main()
