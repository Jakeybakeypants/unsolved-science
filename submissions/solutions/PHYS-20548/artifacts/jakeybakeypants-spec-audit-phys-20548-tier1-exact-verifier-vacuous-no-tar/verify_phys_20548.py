import math
from fractions import Fraction

# PHYS-20548: 'Density-functional expansion methods: grand challenges'
# Catalog: tier1_formal + exact_numeric_verifier, 'zero approximation'.
# The statement names no target quantity, functional, system, or claim.
# Show that any trivially true exact identity satisfies the stated criteria,
# and that the criteria cannot discriminate real DFT progress.

def exact_numeric_verifier(payload):
    # Faithful implementation of the only stated criterion:
    # exact algebraic/numeric check with zero approximation.
    lhs = payload['lhs']
    rhs = payload['rhs']
    return lhs == rhs

# Exploit 1: a trivial exact identity unrelated to density-functional expansions.
trivial = {'lhs': Fraction(1, 3) + Fraction(1, 6), 'rhs': Fraction(1, 2)}
print('trivial identity 1/3+1/6==1/2 accepted:', exact_numeric_verifier(trivial))

# Exploit 2: a tautology tagged as a DFT claim (E_xc expansion at zero order).
taut = {'claim': 'DFTB zeroth-order E[rho0] expansion', 'lhs': Fraction(7), 'rhs': Fraction(7)}
print('tautology tagged as DFT accepted:', exact_numeric_verifier(taut))

# Exploit 3: the real challenge (expansion truncation error of E[rho0+d] in
# powers of d) is inherently approximate; exact verification with float
# arithmetic rejects a correct statement, while Fractions accept only a
# rational truncation, showing exact tier cannot express the actual question.
rho0 = Fraction(1, 2)
d = Fraction(1, 10)
# toy LDA-like exchange E(rho) = rho**(4/3): exact value is irrational.
exact_float = (float(rho0 + d)) ** (4.0 / 3.0)
second_order = float(rho0) ** (4/3) + (4/3) * float(rho0) ** (1/3) * float(d) \
    + 0.5 * (4/9) * float(rho0) ** (-2/3) * float(d) ** 2
err = abs(exact_float - second_order)
print('2nd-order expansion residual (nonzero, so zero-approximation tier cannot certify):', err)
print('residual > 0:', err > 0)

# Exploit 4: the verifier has no problem-specific input, so one payload
# 'solves' the problem identically regardless of the title.
print('same payload accepted for any title:', exact_numeric_verifier(trivial))
assert exact_numeric_verifier(trivial) and exact_numeric_verifier(taut) and err > 0
print('PROOF: criteria accept vacuous identities; real expansion question is approximate, so tier1_formal/exact mismatches the problem.')
