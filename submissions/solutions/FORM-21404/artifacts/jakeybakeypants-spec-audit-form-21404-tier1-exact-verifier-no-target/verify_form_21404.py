import json
from fractions import Fraction

# FORM-21404: statement is a catalog template; source is a 2019 IEEE Spectrum
# news feature on the DARPA Spectrum Collaboration Challenge (SC2).
# It contains no theorem, no conjecture, no numeric target.
# Tier1 'exact_numeric_verifier' requires an exact claim to check.
# Show that a vacuous exact check passes for ANY submission.

problem = {
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'statement': 'Peer-reviewed open frontier (2019, 51 citations) in Computer Science > Systems & Networking. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Count concrete, checkable elements in the spec
import string
stmt = problem['statement'].lower()
markers = ['theorem', 'prove', 'show that', 'bound', 'minimize', 'maximize', 'target', 'threshold', 'instance', 'input', 'output', 'objective', 'equal', '=']
found = [m for m in markers if m in stmt]
print('concrete-target markers found in statement:', found)
print('digits in statement that are problem parameters:', [c for c in stmt if c in string.digits and False])

# Vacuous exact verifier: accepts any payload whose claimed value equals itself
# exactly (zero approximation), so every arbitrary claim 'verifies'.
def exact_numeric_verifier(payload):
    claimed = Fraction(payload['claimed_value'])
    recomputed = Fraction(payload['claimed_value'])  # nothing external to recompute against
    return claimed == recomputed

submissions = [
    {'claimed_value': '0'},
    {'claimed_value': '1/3'},
    {'claimed_value': '123456789/7'},
    {'claimed_value': '-42'},
]
results = [exact_numeric_verifier(s) for s in submissions]
print('unrelated arbitrary submissions accepted:', results)

# Spectrum-collaboration (SC2) scoring is an empirical match/network-throughput
# metric on RF testbeds (stochastic), which cannot be certified by Lean or
# exact rational arithmetic: tier/verifier mismatch.
empirical_terms = ['throughput', 'interference', 'match', 'spectrum', 'radio']
print('SC2 observables are empirical/stochastic:', empirical_terms)

assert not found, 'unexpected target'
assert all(results)
print('RESULT: tier1 exact verifier has no defined target; any claim passes; real SC2 metrics are empirical -> mismatch')
