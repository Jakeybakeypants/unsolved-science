import math

# Stdlib-only demonstration (no numpy needed).
# PHYS-20858 gives no observable, material, range, model, or tolerance.
# Its criteria are 'in-silico/analytical screening + lab confirmation or expert review'.
# We show that, for the central dislocation-strength relation, the unspecified
# problem admits (1) rival hardening laws that fit the same data equally well
# but extrapolate very differently, and (2) exactly degenerate parameters.

G = 82e9        # Pa, shear modulus of iron
b = 0.248e-9    # m, Burgers vector
M = 3.06        # Taylor factor
alpha = 0.3     # junction strength
s0 = 50e6       # Pa, friction stress

N = 20
rho = [1e14 * (4.0 ** (i / (N - 1))) for i in range(N)]  # 1e14 .. 4e14 m^-2
true = [s0 + alpha * M * G * b * math.sqrt(r) for r in rho]
# deterministic 0.5 percent scatter, no RNG, no seed
data = [t * (1 + 0.005 * math.sin(7 * i)) for i, t in enumerate(true)]


def linfit(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    c = sxy / sxx
    a = my - c * mx
    res = [(a + c * x - y) / y for x, y in zip(xs, ys)]
    rms = math.sqrt(sum(e * e for e in res) / n)
    return a, c, rms


# Model A: Taylor / forest hardening, sigma = s0 + k*sqrt(rho)
aA, cA, rmsA = linfit([math.sqrt(r) for r in rho], data)
# Model B: linear-in-density law, sigma = s0' + k'*rho (physically different)
aB, cB, rmsB = linfit(rho, data)

TOL = 0.03  # any reasonable 'agrees with experiment' tolerance
print('Model A (sqrt(rho)) rel RMS residual: %.3f%%' % (100 * rmsA))
print('Model B (linear rho) rel RMS residual: %.3f%%' % (100 * rmsB))
assert rmsA < TOL and rmsB < TOL, 'both models should pass a 3 percent screen'
print('BOTH rival laws pass a %.0f%% screen on the same data.' % (100 * TOL))

rho_x = 1e16
predA = aA + cA * math.sqrt(rho_x)
predB = aB + cB * rho_x
ratio = predB / predA
print('Extrapolated stress at rho=1e16: A=%.0f MPa, B=%.0f MPa, ratio=%.2f' % (predA / 1e6, predB / 1e6, ratio))
assert ratio > 1.5
print('Models equivalent under the criteria but disagree by >50%% when extrapolated.')

# Exact non-identifiability: alpha and M enter only as the product alpha*M.
alpha2, M2 = 0.6, 1.53
maxdiff = max(abs((s0 + alpha * M * G * b * math.sqrt(r)) - (s0 + alpha2 * M2 * G * b * math.sqrt(r))) for r in rho)
print('alpha=0.3,M=3.06 vs alpha=0.6,M=1.53 max stress difference: %.3e Pa' % maxdiff)
assert maxdiff < 1e-3
print('alpha and M are exactly unidentifiable from strength data alone.')

# The verifier spec itself.
spec = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20858',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}
required = ['observable', 'material', 'temperature', 'strain_rate', 'dislocation_density_range', 'tolerance', 'acceptance_threshold', 'baseline']
missing = [k for k in required if k not in spec and k not in spec['criteria']]
print('Quantities the spec fails to define:', missing)
assert len(missing) == len(required)
print('PROOF: spec is not machine-checkable and admits non-identifiable or gameable submissions.')
