from fractions import Fraction as F

# PHYS-21513 audit: Barausse-Cardoso-Khanna style overspin test of Kerr by a point particle.
# Units G=c=M=1. Equatorial capture of a particle (E, L) by Kerr(a):
#   captured iff E - Omega_H * L >= 0, Omega_H = a / (2 r+), r+ = 1 + sqrt(1 - a^2)
# Overspin iff a + L_abs > (1 + E_abs)^2  (final J > final M^2).
# Everything is exact rational arithmetic (zero approximation), as the criteria demand.

t = F(1, 100)
a = (1 - t * t) / (1 + t * t)          # near-extremal spin, rational
s = 2 * t / (1 + t * t)                # sqrt(1-a^2), exactly rational
assert a * a + s * s == 1
rp = 1 + s
OmH = a / (2 * rp)

def exact_check(E, L, eps_E=F(0), eps_L=F(0)):
    """Exact check; eps_E, eps_L = fractions of E, L radiated away before absorption."""
    Eabs = E * (1 - eps_E)
    Labs = L * (1 - eps_L)
    captured = (Eabs - OmH * Labs) >= 0
    lhs = a + Labs
    rhs = (1 + Eabs) ** 2
    return captured, lhs > rhs, lhs - rhs

E = F(1, 100)
L = E / OmH   # marginal capture

print('a =', a, '=', float(a), ' E =', E, ' L =', L, '=', float(L))

# Model A: pure geodesic test particle (no radiation reaction, no self-force).
capA, overA, margA = exact_check(E, L)
print('Model A (geodesic):          captured=%s overspin=%s margin=%.3e' % (capA, overA, float(margA)))

# Model B: toy radiation-reaction (1%% energy, 2%% angular momentum lost before absorption).
capB, overB, margB = exact_check(E, L, F(1, 100), F(2, 100))
print('Model B (with dissipation):  captured=%s overspin=%s margin=%.3e' % (capB, overB, float(margB)))

print('E^2 (order of 2nd-order self-force terms) = %.3e' % float(E * E))
print('Model-A margin / E^2 = %.3f  (margin is the SAME order as O(E^2) neglected effects)' % float(margA / (E * E)))

# Both computations are exact, zero-approximation, reproducible. They give opposite
# verdicts on the 'cosmic censorship violated?' question. The spec never pins which
# physical model (geodesic vs. flux-corrected vs. self-force) the exact check must encode,
# so an exact_numeric_verifier would accept the model-A computation as a 'verified' result.
assert capA and overA and capB and (not overB)
print('PROOF: exact arithmetic is fine in both models, but the verdict flips (overspin True -> False).')
print('The title effect (radiation reaction + self-force) is not encoded by any exact check the criteria define.')
