import json
from fractions import Fraction

SPEC = {
    'id': 'FORM-21904',
    'title': 'AI Agent Swarms as Researchers: Progress, Challenges, and Open Questions',
    'statement': 'Peer-reviewed open frontier (2026, 0 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-21904',
}

# 1. Does the spec name ANY problem-specific object? (target quantity, input schema, theorem, threshold)
topic_terms = ['agent', 'swarm', 'research', 'autonom', 'discover', 'benchmark score',
               'theorem', 'target', 'threshold', 'input schema', 'bound', 'instance']
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
hits = [t for t in topic_terms if t in text]
print('problem-specific terms found in statement+criteria:', hits)
print('title-specific terms (agent/swarm) in criteria:', [t for t in ['agent', 'swarm'] if t in SPEC['criteria'].lower()])
print('verifier_repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])

# 2. Literal implementation of the stated criteria: exact arithmetic, zero tolerance.
#    Nothing in the spec links the payload to FORM-21904, so the check is payload-self-contained.
def literal_verifier(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs  # zero approximation

trivial_submissions = [
    {'name': 'one_plus_one', 'lhs': '1/1', 'rhs': '2/1'},
]
# need lhs to be computed: build exact identities
subs = [
    ('1+1=2', {'lhs': Fraction(1) + Fraction(1), 'rhs': Fraction(2)}),
    ('3*(1/3)=1', {'lhs': Fraction(1, 3) * 3, 'rhs': Fraction(1)}),
    ('harmonic H_10 exact', {'lhs': sum(Fraction(1, k) for k in range(1, 11)), 'rhs': Fraction(7381, 2520)}),
    # contradictory 'research conclusions' both encoded as the same vacuous identity
    ('CLAIM swarms beat single agents (vacuous)', {'lhs': Fraction(5, 10), 'rhs': Fraction(1, 2)}),
    ('CLAIM swarms do NOT beat single agents (vacuous)', {'lhs': Fraction(2, 4), 'rhs': Fraction(1, 2)}),
]
accepted = 0
for name, p in subs:
    ok = literal_verifier(p)
    accepted += ok
    print(f'{name:55s} -> accepted={ok}')
print(f'accepted {accepted}/{len(subs)} unrelated / mutually contradictory payloads')

# 3. Tier mismatch: the source is a position/survey-style paper (progress, challenges, open questions).
#    An exact_numeric_verifier needs a fixed target value; count the targets the spec supplies.
print('numeric targets / theorem statements supplied by spec:', 0)

assert not hits
assert accepted == len(subs)
print('PROOF: criteria are satisfiable by any exact identity; no checkable link to FORM-21904 exists.')
