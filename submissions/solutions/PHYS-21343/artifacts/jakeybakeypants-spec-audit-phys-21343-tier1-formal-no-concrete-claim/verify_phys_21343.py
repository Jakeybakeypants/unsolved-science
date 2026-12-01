import math

spec = {
    'id': 'PHYS-21343',
    'title': 'Special issue: Open questions and next steps in astrobiology in Europe – celebrating 20 years of EANA',
    'subfield': 'Astrophysics & Cosmology',
    'statement': 'Peer-reviewed open frontier (2022, 1 citations) in Physics & Astronomy > Astrophysics & Cosmology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: statement contains no mathematical/physical claim (no quantity, equation, bound, object)
claim_markers = ['prove', 'show that', 'determine', 'compute', 'find', 'bound', 'equation', 'theorem', 'conjecture', '=', '<', '>=', 'for all', 'there exists']
stmt = spec['statement'].lower().replace('>', ' ')
hits = [m for m in claim_markers if m in stmt]
print('claim markers found in statement:', hits)

# Check 2: a formally checkable target needs a Lean/Coq proposition; none is given
has_target = any(k in spec['statement'].lower() for k in ['theorem', 'lemma', 'proposition', 'def '])
print('formal target present:', has_target)

# Check 3: a trivial vacuous artifact satisfies the stated criteria literally
# 'exact verification with zero approximation' of an unspecified quantity: any exact identity passes.
from fractions import Fraction
vacuous = Fraction(1, 3) + Fraction(2, 3) == 1
lean_vacuous = 'theorem t : True := trivial'
print('vacuous exact check passes:', vacuous)
print('vacuous Lean artifact:', lean_vacuous)

# Check 4: domain/title mismatch (astrobiology special-issue editorial vs astrophysics & cosmology; formal tier)
title = spec['title'].lower()
astro_cosmo_terms = ['cosmolog', 'galax', 'stellar', 'dark matter', 'black hole', 'redshift']
print('cosmology terms in title:', [t for t in astro_cosmo_terms if t in title])
print('title is editorial for special issue:', 'special issue' in title)

assert not hits and not has_target and vacuous
print('RESULT: no checkable claim; tier1 exact verifier accepts any vacuous exact artifact; subfield mismatched')
