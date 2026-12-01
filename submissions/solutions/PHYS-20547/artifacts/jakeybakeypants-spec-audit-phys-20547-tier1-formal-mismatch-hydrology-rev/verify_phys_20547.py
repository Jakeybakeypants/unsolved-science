from fractions import Fraction as F
import random

# PHYS-20547: 'Grand Challenges Related to the Assessment of Climate Change
# Impacts on Freshwater Resources' (a 2014 review/perspective, ASCE J. Hydrologic Eng.).
# Catalog gives tier1_formal + exact_numeric_verifier, 'zero approximation'.
# The problem names no target quantity, no input schema and no acceptance predicate.
# Any concrete exact check a contributor can write is therefore either a tautology or
# representation-dependent. The checks below stand in for the pending verifier.

KEYS = ('P', 'ET', 'Q', 'dS')

def exact_verify(payload):
    """Exact-arithmetic water-balance closure: P - ET - Q - dS == 0."""
    P, ET, Q, dS = (F(payload[k]) for k in KEYS)
    return P - ET - Q - dS == 0

def physically_valid(p):
    P, ET, Q, dS = (F(p[k]) for k in KEYS)
    return P >= 0 and ET >= 0 and Q >= 0 and ET <= P + abs(dS) + 10**6

# --- Exploit 1: closure is satisfiable by construction (dS defined as the residual)
random.seed(1)
pass_cnt = 0
invalid_but_pass = 0
N = 2000
for _ in range(N):
    P = F(random.randint(-10**6, 10**6), 97)
    ET = F(random.randint(-10**6, 10**6), 89)
    Q = F(random.randint(-10**6, 10**6), 83)
    pl = {'P': str(P), 'ET': str(ET), 'Q': str(Q), 'dS': str(P - ET - Q)}
    ok = exact_verify(pl)
    pass_cnt += ok
    if ok and not (P >= 0 and ET >= 0 and Q >= 0):
        invalid_but_pass += 1
print(f'Exploit 1: {pass_cnt}/{N} random payloads pass exact verification;')
print(f'  {invalid_but_pass} of them have negative precipitation/ET/runoff (physically impossible).')
assert pass_cnt == N and invalid_but_pass > 0.5 * N

# --- Exploit 2: contradictory climate-impact claims both pass
base_Q = F(300)
P, ET = F(800), F(500)
scen_wetter = {'P': '800', 'ET': '500', 'Q': str(base_Q * F(12, 10)), 'dS': str(P - ET - base_Q * F(12, 10))}
scen_drier = {'P': '800', 'ET': '500', 'Q': str(base_Q * F(8, 10)), 'dS': str(P - ET - base_Q * F(8, 10))}
r1, r2 = exact_verify(scen_wetter), exact_verify(scen_drier)
print(f'Exploit 2: runoff +20% passes={r1}; runoff -20% passes={r2} (same P, ET, opposite impact)')
assert r1 and r2

# --- Exploit 3: 'zero approximation' is representation-dependent
vals = {'P': '0.3', 'ET': '0.1', 'Q': '0.2', 'dS': '0'}
exact_from_strings = exact_verify(vals)
float_residual = float(vals['P']) - float(vals['ET']) - float(vals['Q']) - float(vals['dS'])
float_zero = (float_residual == 0.0)
exact_from_float_objs = F(float(vals['P'])) - F(float(vals['ET'])) - F(float(vals['Q'])) == 0
print(f'Exploit 3: same data -> decimal-string exact={exact_from_strings}, '
      f'float zero-tolerance={float_zero} (residual {float_residual:.3e}), '
      f'Fraction(float)={exact_from_float_objs}')
assert exact_from_strings and not float_zero and not exact_from_float_objs

print('CONCLUSION: tier1_formal/exact_numeric_verifier cannot encode any content of this review.')
print('Passing is tautological (dS as residual), accepts physically impossible and contradictory')
print('claims, and depends on number encoding. It certifies nothing about freshwater climate impacts.')
