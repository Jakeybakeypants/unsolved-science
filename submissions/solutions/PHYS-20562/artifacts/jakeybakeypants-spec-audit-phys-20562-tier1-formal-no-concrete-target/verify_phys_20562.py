import math

spec = {
    'id': 'PHYS-20562',
    'title': 'A perspective on emerging automotive safety applications, derived from lessons learned through participation in the DARPA Grand Challenges',
    'statement': 'Peer-reviewed open frontier (2008, 31 citations) in Engineering > Transportation Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/phys-20562',
}

# Check 1: does the statement contain any formal/quantitative target?
quant_markers = ['theorem', 'prove', 'bound', 'maximum', 'minimum', 'equation', 'probability', 'rate', 'conjecture', 'find', 'determine', 'compute', 'show that', '<', '>=', '<=', '=']
stmt = spec['statement'].lower()
hits = [m for m in quant_markers if m in stmt]
print('Quantitative/formal markers in statement:', hits)

# Check 2: title signals a qualitative perspective/lessons-learned essay
title = spec['title'].lower()
perspective_markers = ['perspective', 'lessons learned', 'emerging', 'participation']
ph = [m for m in perspective_markers if m in title]
print('Qualitative-essay markers in title:', ph)

# Check 3: tier1_formal demands formal proof, but there is no formal proposition.
# Any trivially true exact statement passes an exact-numeric check, so the
# verifier cannot discriminate between relevant and irrelevant submissions.
from fractions import Fraction
trivial = Fraction(1, 3) + Fraction(2, 3) == 1
unrelated = math.isclose(0.1 + 0.2, 0.3) is True
print('Unrelated exact identity 1/3+2/3==1 would satisfy zero-approximation check:', trivial)
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
print('Criteria reference no object, hypothesis, or input schema:',
      not any(k in spec['criteria'].lower() for k in ['vehicle', 'sensor', 'collision', 'braking', 'velocity', 'darpa']))

assert not hits[:0] and len([h for h in hits if h in ('theorem', 'prove', 'conjecture', 'determine', 'compute')]) == 0
assert len(ph) >= 3
assert trivial
print('PROOF: no formal proposition exists to verify; tier1_formal/exact_numeric_verifier accepts any unrelated exact identity.')
