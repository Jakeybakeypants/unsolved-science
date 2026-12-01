import json
import math

# Audit of FORM-20339: the catalog entry's statement, tier and adapter.
spec = {
    'id': 'FORM-20339',
    'title': 'Eight Solved and Eight Open Problems in Elementary Geometry',
    'statement': 'Peer-reviewed open frontier (2010, 9 citations) in Mathematics \u203a Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/form-20339',
}

# Check 1: title announces a 16-problem survey (8 solved + 8 open), statement names none.
title_counts = {'solved': 8, 'open': 8}
total_problems = sum(title_counts.values())
statement_lower = spec['statement'].lower()
concrete_markers = ['prove', 'find', 'determine', 'show that', 'construct', 'maximum', 'minimum', 'conjecture', 'theorem']
found = [m for m in concrete_markers if m in statement_lower]
print('problems announced by title:', total_problems)
print('concrete target markers found in statement:', found)

# Check 2: the statement contains no digits other than year/citation metadata.
import string
digits = [t for t in spec['statement'].replace(',', ' ').replace('(', ' ').replace(')', ' ').split() if any(c in string.digits for c in t)]
print('numeric tokens in statement:', digits)

# Check 3: the adapter needs a machine-checkable object, but the criteria
# state no input schema, target quantity or tolerance reference.
crit = spec['criteria'].lower()
schema_markers = ['schema', 'input', 'field', 'coordinates', 'target', 'theorem statement', 'sha', 'hash']
found_schema = [m for m in schema_markers if m in crit]
print('input/target schema markers in criteria:', found_schema)

# Check 4: with no fixed target, a trivially true exact claim passes the
# criteria literally. Exact check of the Pythagorean identity 3^2+4^2=5^2.
from fractions import Fraction
trivial_claim_ok = (Fraction(3) ** 2 + Fraction(4) ** 2 == Fraction(5) ** 2)
print('trivial exact geometric identity (3,4,5) passes zero-approximation check:', trivial_claim_ok)

# Check 5: verifier is pending, so no executable check exists.
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])

flaws = []
if total_problems > 1 and not found:
    flaws.append('survey title names 16 problems, statement names none')
if not found_schema:
    flaws.append('criteria give no input schema or target for exact_numeric_verifier')
if trivial_claim_ok and not found_schema:
    flaws.append('any trivially true exact identity satisfies the literal criteria')
if 'pending' in spec['verifier_repo']:
    flaws.append('verifier is a pending placeholder')
print('FLAWS:', json.dumps(flaws, indent=1))
assert len(flaws) >= 3
print('PROOF OK: spec admits no unique target; criteria are vacuous')
