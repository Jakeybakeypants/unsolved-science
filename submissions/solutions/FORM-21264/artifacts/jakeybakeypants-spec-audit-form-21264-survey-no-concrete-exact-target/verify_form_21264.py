import json

spec = {
    'title': 'Mathematics open problems in China in the past 13 years : Investigations and challenges',
    'subfield': 'Number Theory',
    'statement': 'Peer-reviewed open frontier (2006, 0 citations) in Mathematics > Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: the statement contains no concrete mathematical object/claim.
math_markers = ['prove', 'conjecture', 'theorem', 'for all', 'there exists', 'prime', 'integer', 'bound', 'equation', '=', '<', '>=']
stmt = spec['statement'].lower()
found = [m for m in math_markers if m in stmt and m not in ('>',)]
# '>' appears only as the breadcrumb separator, not a relation
print('math markers in statement:', found)

# Check 2: title describes a survey (investigations and challenges), many problems.
print('title is survey-like:', 'investigations' in spec['title'].lower() and 'problems' in spec['title'].lower())

# Check 3: subfield mismatch: title spans all of mathematics, label says Number Theory.
broad = 'mathematics open problems' in spec['title'].lower()
print('title covers all mathematics but subfield is single:', broad, spec['subfield'])

# Check 4: a verifier cannot be defined without a target. Model it: any payload is
# vacuously accepted by the criteria since there is no predicate to check.
def criteria_predicate(payload):
    # The only content-bearing requirement: 'exact, zero approximation'.
    # No target statement is specified, so the predicate is independent of the problem.
    return isinstance(payload, dict) and payload.get('exact', False)

trivial_payloads = [
    {'exact': True, 'claim': '1+1=2'},
    {'exact': True, 'claim': 'sqrt(2) is irrational'},
    {'exact': True, 'claim': 'unrelated Lean lemma Nat.add_comm'},
]
results = [criteria_predicate(p) for p in trivial_payloads]
print('unrelated trivial exact payloads accepted:', results)

# Check 5: the verifier_repo is a pending placeholder, so no checker pins the target.
verifier_repo = 'verifiers/pending/form-21264'
print('verifier is pending placeholder:', 'pending' in verifier_repo)

assert not found, found
assert all(results)
print('PROOF: spec has no concrete target; tier1_formal/exact_numeric_verifier criteria accept unrelated exact claims.')
