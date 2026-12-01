import json

spec = {
    'title': 'Definition of work: unsolved problem in classical mechanics',
    'field': 'Mathematics',
    'subfield': 'Number Theory',
    'statement': 'Peer-reviewed open frontier (2020, 1 citations) in Mathematics \u203a Number Theory. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: title topic vs classified subfield
physics_terms = ['mechanics', 'work', 'classical', 'force', 'energy']
nt_terms = ['prime', 'integer', 'modular', 'diophantine', 'divisor', 'congruence', 'zeta']
title = spec['title'].lower()
phys_hits = [t for t in physics_terms if t in title]
nt_hits = [t for t in nt_terms if t in title]
print('title physics-term hits:', phys_hits)
print('title number-theory-term hits:', nt_hits)
mismatch = len(phys_hits) > 0 and len(nt_hits) == 0
print('title/subfield mismatch:', mismatch)

# Check 2: does the statement contain any concrete mathematical object?
stmt = spec['statement']
concrete_markers = ['conjecture', 'prove', 'show that', 'for all', 'there exist', 'theorem', '=', '<', '>', 'integer', 'function']
found = [m for m in concrete_markers if m in stmt.lower()]
print('concrete-target markers in statement:', found)
no_target = len(found) == 0
print('statement defines no concrete target:', no_target)

# Check 3: vacuous exact verifier - no input schema, no reference answer
crit = spec['criteria'].lower()
has_instance = any(k in crit for k in ['input', 'schema', 'instance', 'target', 'claim', 'statement of', 'theorem'])
print('criteria specify checkable instance/target:', has_instance)

# Check 4: a trivially true exact numeric claim would satisfy the generic criteria
from fractions import Fraction
trivial = Fraction(1, 3) + Fraction(2, 3) == 1
print('trivial exact identity passes zero-approximation check:', trivial)

print('title/field/statement/verifier disagree:', mismatch and no_target and not has_instance and trivial)
assert mismatch and no_target and not has_instance and trivial
print('PROOF: spec is unfalsifiable; any exact identity or unrelated Lean proof satisfies the criteria.')
