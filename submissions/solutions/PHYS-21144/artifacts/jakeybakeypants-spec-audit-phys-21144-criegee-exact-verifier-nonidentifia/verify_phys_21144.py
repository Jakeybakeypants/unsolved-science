from fractions import Fraction as F

# PHYS-21144: 'Open questions on the reactivity of Criegee intermediates'.
# Catalog: tier1_formal + exact_numeric_verifier, 'zero approximation'.
# The underlying science is empirical gas-phase kinetics (rate coefficients
# with uncertainties, water monomer vs dimer reactivity, etc.).

print('=== Demo 1: exact float equality is ill-defined for the same observable ===')
k1, k2, k3 = 1.1e-12, 2.2e-12, 3.3e-12
sum_a = (k1 + k2) + k3
sum_b = k1 + (k2 + k3)
print('sum_a =', repr(sum_a), ' sum_b =', repr(sum_b), ' equal?', sum_a == sum_b)
print('0.1+0.2 == 0.3 ->', 0.1 + 0.2 == 0.3)
float_false_negative = (sum_a != sum_b) or (0.1 + 0.2 != 0.3)
print('Zero-tolerance float check rejects mathematically identical totals:', float_false_negative)

print()
print('=== Demo 2: non-identifiability of water monomer vs dimer channels ===')
# k_obs = kM*[H2O] + kD*[H2O]^2, [H2O] in units of 1e17 cm^-3 (abstract units).
def kobs(kM, kD, W):
    return kM * W + kD * W * W

W_lab = F(4)
kM_A, kD_A = F(1, 2), F(3, 10)          # monomer-dominated-ish set
t = F(1, 10)
kM_B, kD_B = kM_A + W_lab * t, kD_A - t  # different physical model, same data

lab_A = kobs(kM_A, kD_A, W_lab)
lab_B = kobs(kM_B, kD_B, W_lab)
print('Lab-condition k_obs A =', lab_A, ' B =', lab_B, ' exactly equal:', lab_A == lab_B)
print('Parameters A:', (kM_A, kD_A), ' B:', (kM_B, kD_B))

W_dry = F(1, 4)
W_hum = F(20)
for name, W in (('dry', W_dry), ('humid', W_hum)):
    a = kobs(kM_A, kD_A, W)
    b = kobs(kM_B, kD_B, W)
    print(f'{name:5s} W={float(W):6.2f}: kA={float(a):9.4f} kB={float(b):9.4f} ratio B/A={float(b/a):.3f}')

# Exact verifier that only checks exact reproduction of submitted measurement
def exact_verifier(claim, data):
    return kobs(claim['kM'], claim['kD'], data['W']) == data['kobs']

data = {'W': W_lab, 'kobs': lab_A}
passA = exact_verifier({'kM': kM_A, 'kD': kD_A}, data)
passB = exact_verifier({'kM': kM_B, 'kD': kD_B}, data)
print('Exact verifier accepts A:', passA, ' accepts B:', passB)

print()
print('=== Demo 3: tautological self-consistency pass for a fabricated constant ===')
# A contributor can invent any rate coefficient and 'verify' it exactly against
# data derived from itself; no external ground truth (literature/experiment) is pinned.
fake = {'kM': F(10**6), 'kD': F(0)}
fake_data = {'W': F(7), 'kobs': kobs(F(10**6), F(0), F(7))}
fake_pass = exact_verifier(fake, fake_data)
print('Fabricated kM=1e6 passes exact verifier:', fake_pass)

assert lab_A == lab_B and passA and passB and fake_pass and float_false_negative
assert kobs(kM_A, kD_A, W_hum) != kobs(kM_B, kD_B, W_hum)
print()
print('PROOF: exact/zero-approximation verification cannot distinguish physically different Criegee')
print('kinetic models (non-identifiable) and accepts self-generated constants; no formal target exists.')
