from fractions import Fraction as F

# PHYS-20821 criteria: 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric
# verification with zero approximation'. The statement contains no concrete
# target quantity, reference value, or theorem, so any exact identity passes.

def exact_numeric_verifier(payload):
    # Faithful model of the only checkable requirement: exact (zero-error) equality.
    lhs = F(payload['lhs'])
    rhs = F(payload['rhs'])
    return lhs == rhs

# Perfect-plastic ice: H = tau / (rho * g * slope), all exact rationals.
rho = F(917)
g = F(981, 100)

def reconstruction(tau, slope):
    H = tau / (rho * g * slope)
    return {'lhs': str(H * rho * g * slope), 'rhs': str(tau), 'H': H}

# Two mutually contradictory paleo-ice-sheet reconstructions (thin vs thick ice
# for the same site), the very dispute the source paper calls unsolved.
thin = reconstruction(F(50000), F(1, 100))
thick = reconstruction(F(150000), F(1, 100))
print('thin  H (m):', float(thin['H']), 'verifier accepts:', exact_numeric_verifier(thin))
print('thick H (m):', float(thick['H']), 'verifier accepts:', exact_numeric_verifier(thick))

# A completely unrelated trivial identity also passes.
trivial = {'lhs': '1/3', 'rhs': '2/6'}
print('trivial 1/3 == 2/6 accepted:', exact_numeric_verifier(trivial))

assert exact_numeric_verifier(thin) and exact_numeric_verifier(thick) and exact_numeric_verifier(trivial)
assert thin['H'] != thick['H']
print('PROOF: contradictory reconstructions (ratio %.2f) and a trivial identity all pass; verifier has no target.' % float(thick['H'] / thin['H']))
