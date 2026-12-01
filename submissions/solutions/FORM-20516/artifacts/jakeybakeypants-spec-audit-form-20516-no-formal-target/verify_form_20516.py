import json
import math

problem = {
    'id': 'FORM-20516',
    'title': 'Federated learning with context-aware client collaboration: Challenges, advances, and open problems',
    'subfield': 'Cybersecurity & Cryptography',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'verifier_repo': 'verifiers/pending/form-20516',
    'statement': 'Peer-reviewed open frontier (2026, 3 citations) in Computer Science > Cybersecurity & Cryptography. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: does the statement contain any concrete mathematical object?
math_tokens = ['theorem', 'prove', 'bound', 'lemma', 'conjecture', 'for all', 'there exists',
               'minimize', 'maximize', 'epsilon', 'convergence', 'rate', 'privacy budget', 'n =', 'f(']
text = (problem['statement'] + ' ' + problem['criteria']).lower()
found = [t for t in math_tokens if t in text]
print('Concrete math tokens found in statement+criteria:', found)

# Check 2: verifier is pending, so nothing is actually executable.
print('verifier_repo is pending:', 'pending' in problem['verifier_repo'])

# Check 3: a trivially true exact identity passes an unconstrained exact verifier.
def exact_numeric_verifier(claim):
    # Models the criteria as written: exact, zero approximation, no target specified.
    a, b = claim['lhs'], claim['rhs']
    return a == b

vacuous_claims = [
    {'name': '1+1 == 2', 'lhs': 1 + 1, 'rhs': 2},
    {'name': 'FedAvg weights of 4 equal clients sum to 1', 'lhs': sum([0.25] * 4), 'rhs': 1.0},
    {'name': '0 == 0', 'lhs': 0, 'rhs': 0},
]
accepted = 0
for c in vacuous_claims:
    ok = exact_numeric_verifier(c)
    accepted += ok
    print('ACCEPTED' if ok else 'rejected', '-', c['name'])
print('Vacuous claims accepted: %d/%d' % (accepted, len(vacuous_claims)))

# Check 4: tier/source mismatch. Source is a survey ('Challenges, advances, and open problems').
survey_markers = ['challenges', 'advances', 'open problems']
is_survey = all(m in problem['title'].lower() for m in survey_markers)
print('Title is survey-style:', is_survey)

# Check 5: domain mismatch. Federated learning is ML; subfield claims cryptography.
print('Title mentions cryptography/security terms:',
      any(k in problem['title'].lower() for k in ['crypto', 'security', 'attack', 'privacy']))

assert len(found) == 0 and accepted == len(vacuous_claims) and is_survey
print('PROOF: no formal target, exact verifier accepts any vacuous identity, source is a survey.')
