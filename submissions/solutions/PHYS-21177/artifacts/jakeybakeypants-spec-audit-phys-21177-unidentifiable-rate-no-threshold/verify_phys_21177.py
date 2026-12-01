import math

# Stdlib-only demo (no numpy needed).
# Simplified calcite rate law: R = k * roughness * (1 - Omega)**n  [mol m^-2 s^-1 geometric]
# Mass loss of a tablet over time t: M = R * A_geo * t * MW
MW = 100.09  # g/mol CaCO3
A_GEO = 1.0e-3  # m^2
T = 30 * 86400.0  # 30 days in seconds

def mass_loss(k, rough, n, omega):
    r = k * rough * (1.0 - omega) ** n
    return r * A_GEO * T * MW

# Case 1: k and surface roughness are perfectly degenerate.
kA, roughA, nA = 1.0e-9, 1.0, 1.0
kB, roughB, nB = 0.5e-9, 2.0, 1.0
print('--- Degeneracy of k vs roughness (same n) ---')
for om in (0.0, 0.3, 0.6, 0.9):
    a = mass_loss(kA, roughA, nA, om)
    b = mass_loss(kB, roughB, nB, om)
    print('Omega=%.1f  A=%.6e g  B=%.6e g  ratio=%.12f' % (om, a, b, a / b))
    assert math.isclose(a, b, rel_tol=1e-12)

# Case 2: reaction order n is not identified by a single-saturation measurement.
om0 = 0.3
nC = 2.0
kC = kA * (1 - om0) ** nA / (1 - om0) ** nC  # match A exactly at Omega=0.3
a0 = mass_loss(kA, roughA, nA, om0)
c0 = mass_loss(kC, roughA, nC, om0)
print('--- Same single-stream measurement, different mechanisms ---')
print('At Omega=0.3: A=%.6e  C=%.6e  ratio=%.12f' % (a0, c0, a0 / c0))
assert math.isclose(a0, c0, rel_tol=1e-12)
om1 = 0.9
a1 = mass_loss(kA, roughA, nA, om1)
c1 = mass_loss(kC, roughA, nC, om1)
print('At Omega=0.9 (near-saturated stream): A=%.6e  C=%.6e  ratio C/A=%.3f' % (a1, c1, c1 / a1))
assert c1 / a1 < 0.5

# Case 3: normalization conflation (geometric vs BET area) shifts the reported rate.
bet_factor = 8.0
rate_geo = mass_loss(kA, roughA, nA, 0.3) / MW / (A_GEO * T)
rate_bet = rate_geo / bet_factor
print('--- Normalization ---')
print('Rate per geometric area = %.3e, per BET area = %.3e (x%.1f apart)' % (rate_geo, rate_bet, bet_factor))

# Case 4: the stated criteria contain no numeric acceptance rule.
criteria = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
has_number = any(ch.isdigit() for ch in criteria)
print('Criteria contain any numeric tolerance/threshold: %s' % has_number)
assert not has_number
print('RESULT: observable is non-identifiable and criteria are unfalsifiable; any rate claim can be defended.')
