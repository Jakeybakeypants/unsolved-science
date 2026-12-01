import math

# Spec of PHYS-21241 as given in the catalog
spec = {
    'title': 'Multiscale Perspectives on Solid-Phase Astrochemistry: Laboratory, Computation, and Open Questions',
    'subfield': 'Astrophysics & Cosmology',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'statement': 'Peer-reviewed open frontier (2025, 12 citations) in Physics & Astronomy > Astrophysics & Cosmology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'verifier_repo': 'verifiers/pending/phys-21241',
}

# 1. Statement contains no quantity, equation, or theorem to prove.
math_tokens = ['=', '<', '>=', 'theorem', 'lemma', 'prove', 'equation', 'rate', 'K', 'eV', 'cm', 'mol']
found = [t for t in math_tokens if t.lower() in spec['statement'].lower().replace('>', ' ')]
print('target tokens found in statement:', found)

# 2. A tier1 exact verifier needs a fixed claim. Model as: verifier accepts any
# submission payload that satisfies an exact check against a claim. With no
# claim defined, the accepted set is determined by the submitter.
def exact_verifier(payload, claim=None):
    # no claim specified in spec -> only internal consistency can be checked
    a, b, c = payload['a'], payload['b'], payload['c']
    return a + b == c

# Submitter picks a trivially true identity that has nothing to do with astrochemistry
trivial = {'a': 2, 'b': 3, 'c': 5}
print('trivial arithmetic accepted as solution:', exact_verifier(trivial))

# Also an unrelated, equally accepted payload
other = {'a': 10**30, 'b': 1, 'c': 10**30 + 1}
print('unrelated exact identity accepted:', exact_verifier(other))

# 3. Physical mismatch: solid-phase astrochemistry quantities (binding energies,
# desorption rates, ice abundances) are empirical/real-valued with measurement
# error; 'zero approximation' exact verification is unattainable.
E_bind = 0.0526  # eV, illustrative water-ice binding energy order, not a claim
k = 8.617333262e-5
T = 10.0
rate = 1e12 * math.exp(-E_bind / (k * T))
print('Arrhenius desorption rate from float math (inexact by construction): %.6e' % rate)
print('float representation exactly equals decimal 0.0526?:', E_bind == 526 / 10000)

assert exact_verifier(trivial) and exact_verifier(other)
print('PROOF: tier1 exact verifier has no target claim; arbitrary identities pass; physics quantities are empirical.')
