from fractions import Fraction
import random

# Problem SOC-20042: 'Environmental Management Systems in the Context of Sustainable
# Development - the Identification of Open Problems' (Business & Management).
# Spec: tier1_formal / exact_numeric_verifier. Criteria: 'Formal proof (Lean 4 / Coq)
# or exact algebraic/numeric verification with zero approximation'.
# The spec supplies NO target quantity, NO formal statement, NO dataset, NO expected value.
# Below is the most faithful verifier implementable from the criteria text alone.

SPEC = {
    'id': 'SOC-20042',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'statement': 'Peer-reviewed open frontier (2020, 9 citations) in Business & Management > Operations & Supply Chain Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

# Count problem-specific target-defining fields available to a verifier.
target_fields = ['target_value', 'formal_statement', 'dataset', 'model', 'tolerance_spec', 'expected_output']
present = [k for k in target_fields if k in SPEC]
print('Target-defining fields present in spec:', len(present), present)


def exact_numeric_verifier(payload):
    # Zero approximation: exact rational equality via Fraction, no floats.
    claims = payload.get('claims', [])
    if not claims:
        return False
    for c in claims:
        lhs = sum((Fraction(a, b) for a, b in c['lhs']), Fraction(0))
        rhs = sum((Fraction(a, b) for a, b in c['rhs']), Fraction(0))
        if lhs != rhs:
            return False
    return True


# 1. Trivial identity passes as 'exact verification' of SOC-20042.
trivial = {'problem_id': 'SOC-20042', 'claims': [{'desc': '2+2=4', 'lhs': [(2, 1), (2, 1)], 'rhs': [(4, 1)]}]}
r1 = exact_numeric_verifier(trivial)
print('Trivial 2+2=4 accepted:', r1)

# 2. Two mutually contradictory management-science 'findings' are BOTH accepted,
# since nothing binds the payload to the paper's content.
claim_reduces = {'problem_id': 'SOC-20042', 'claims': [{'desc': 'EMS adoption reduces waste', 'lhs': [(1, 2), (1, 2)], 'rhs': [(1, 1)]}]}
claim_increases = {'problem_id': 'SOC-20042', 'claims': [{'desc': 'EMS adoption increases waste', 'lhs': [(1, 3), (1, 3), (1, 3)], 'rhs': [(1, 1)]}]}
r2a = exact_numeric_verifier(claim_reduces)
r2b = exact_numeric_verifier(claim_increases)
print('Claim A (EMS reduces waste) accepted:', r2a)
print('Claim B (EMS increases waste, contradicts A) accepted:', r2b)

# 3. Random junk identities, unrelated to the problem, all accepted.
random.seed(0)
n_ok = 0
N = 1000
for _ in range(N):
    a, b = random.randint(1, 99), random.randint(1, 99)
    p = {'problem_id': 'SOC-20042', 'claims': [{'lhs': [(a, b), (a, b)], 'rhs': [(2 * a, b)]}]}
    n_ok += exact_numeric_verifier(p)
print('Random unrelated identities accepted: %d/%d' % (n_ok, N))

# 4. Verifier is strict about floats only (irrelevant rigor): 0.1+0.2 != 0.3 exactly.
fl = Fraction(0.1) + Fraction(0.2) == Fraction(0.3)
print('Float 0.1+0.2==0.3 exact?', fl, '(rigor exists, but on an unrelated object)')

# 5. Same criteria string would be applied verbatim to any problem: no discrimination.
other = dict(SPEC)
other['id'] = 'MATH-00001'
print('Criteria identical across unrelated problems:', other['criteria'] == SPEC['criteria'])

assert len(present) == 0 and r1 and r2a and r2b and n_ok == N and not fl
print('PROOF: tier1_formal/exact_numeric_verifier has no checkable target for SOC-20042; '
      'trivial and contradictory payloads all pass; a Lean proof of 1+1=2 would satisfy the same text.')
