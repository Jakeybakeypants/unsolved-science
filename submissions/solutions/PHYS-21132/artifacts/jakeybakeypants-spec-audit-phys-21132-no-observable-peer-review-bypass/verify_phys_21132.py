import math

# Stdlib-only demonstration (no third-party imports needed).
# PHYS-21132: 'Magnetism in icosahedral quasicrystals: current status and open questions'
# tier3_hybrid_lab / protocol_peer_review. The criteria say only:
# 'reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
# No observable, fit window, background model, tolerance or dataset is defined.

def linfit(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    m = sxy / sxx
    b = my - m * mx
    return m, b

# Deterministic, noise-free synthetic susceptibility of a magnetic quasicrystal:
# chi(T) = C/(T - theta0) + chi0   (Curie-Weiss local moments + T-independent background)
C_TRUE = 0.10      # emu K / mol
THETA_TRUE = -5.0  # K
CHI0 = 2.0e-3      # emu / mol (core diamagnetism + Pauli + Van Vleck)

def chi(T):
    return C_TRUE / (T - THETA_TRUE) + CHI0

def fit_window(t1, t2):
    Ts = [t1 + (t2 - t1) * i / 199.0 for i in range(200)]
    inv = [1.0 / chi(T) for T in Ts]
    m, b = linfit(Ts, inv)
    C = 1.0 / m
    theta = -b / m
    mu_eff = math.sqrt(8.0 * C)  # Bohr magnetons per formula unit
    return theta, C, mu_eff

windows = [(2, 20), (10, 60), (50, 150), (100, 300), (200, 300)]
print('Same data, five equally legitimate Curie-Weiss fit windows:')
print('window(K)     theta_CW(K)   C(emu K/mol)   mu_eff(muB)')
thetas, Cs = [], []
for w in windows:
    th, C, mu = fit_window(*w)
    thetas.append(th)
    Cs.append(C)
    print('%-12s %12.1f %14.4f %13.3f' % (str(w), th, C, mu))

print('True theta0 = %.1f K, true C = %.3f' % (THETA_TRUE, C_TRUE))
spread_theta = max(thetas) - min(thetas)
ratio_C = max(Cs) / min(Cs)
print('theta_CW spread across windows: %.1f K' % spread_theta)
print('C spread (max/min): %.2f x' % ratio_C)
assert spread_theta > 100.0
assert ratio_C > 3.0

# Mock of the verification criteria exactly as written: only two unconstrained flags.
def criteria_as_written(sub):
    stage1 = bool(sub.get('insilico_screening_reproducible'))
    stage2 = bool(sub.get('lab_or_expert_review_ok'))
    return stage1 and stage2

sub_a = {'claim': 'quasicrystal is antiferromagnetic-like, theta_CW=%.0f K' % thetas[3],
         'insilico_screening_reproducible': True, 'lab_or_expert_review_ok': True}
sub_b = {'claim': 'quasicrystal is near-paramagnetic, theta_CW=%.0f K' % thetas[0],
         'insilico_screening_reproducible': True, 'lab_or_expert_review_ok': True}
sub_c = {'claim': 'nonsense: no data at all',
         'insilico_screening_reproducible': True, 'lab_or_expert_review_ok': True}
res = [criteria_as_written(s) for s in (sub_a, sub_b, sub_c)]
print('Criteria-as-written accepts contradictory/empty claims:', res)
assert all(res)
print('PROOF: the spec has no fixed observable/window/background/tolerance, so')
print('reproduction is non-identifiable and the flag-based verifier passes anything.')
