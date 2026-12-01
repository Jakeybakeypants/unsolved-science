import json

spec = {
    'title': 'Digital Scholarship in Scientific Research: Open Questions in Reproducibility and Curation.',
    'statement': 'Peer-reviewed open frontier (2013, 0 citations) in Computer Science > Databases & Information Retrieval. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Does the title+statement contain any formal/mathematical object to prove?
text = (spec['title'] + ' ' + spec['statement']).lower()
math_terms = ['theorem', 'conjecture', 'lemma', 'bound', 'inequality', 'equation',
              'polynomial', 'graph', 'integer', 'prove', 'minimum', 'maximum',
              'asymptotic', 'complexity class', 'np-hard', 'decidab']
found = [w for w in math_terms if w in text]
print('formal/mathematical terms found in title+statement:', found)

# 2. Is the target quantity named anywhere in the verification block?
crit = spec['criteria'].lower()
target_terms = ['target', 'value', 'claim', 'proposition', 'function', 'sequence']
crit_hits = [w for w in target_terms if w in crit]
print('target-specifying terms in criteria:', crit_hits)

# 3. Vacuity demonstration: a trivial exact-arithmetic 'verification' passes
# with zero approximation, yet says nothing about reproducibility/curation.
from fractions import Fraction
trivial_claim = Fraction(1, 3) + Fraction(1, 6) == Fraction(1, 2)
print('trivial exact identity verified exactly:', trivial_claim)

# 4. Because no target is defined, every submission is both unfalsifiable
# and unrejectable: the set of accepted claims is unconstrained.
submissions = [
    {'claim': '1/3+1/6=1/2', 'ok': trivial_claim},
    {'claim': '2+2=4', 'ok': 2 + 2 == 4},
    {'claim': 'unrelated lemma', 'ok': True},
]
accepted = [s['claim'] for s in submissions if s['ok']]
print('accepted unrelated claims under criteria:', accepted)

assert found == []
assert crit_hits == []
assert trivial_claim and len(accepted) == 3
print('RESULT: tier1_formal/exact_numeric_verifier has no identifiable target; '
      'problem is a qualitative digital-scholarship/curation topic, so any '
      'unrelated exact identity satisfies the criteria (tier/topic mismatch).')
