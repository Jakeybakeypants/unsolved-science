import math
import random

# HLTH-20366 audit: the catalog entry never defines the endpoint 'recurrent stroke'.
# With death as a competing risk, three common estimators give three different
# verdicts on the same data. A harmful, mortality-raising arm can also look
# like it 'reduces recurrent stroke'.
# Pure stdlib, so no numpy dependency.

H1 = 0.08      # cause-specific hazard of recurrent stroke, per year, identical in both arms
H2_A = 0.05    # death hazard, arm A (control)
H2_B = 0.25    # death hazard, arm B (harmful, raises mortality only)
T = 5.0
N = 20000


def analytic(h1, h2, t):
    naive = 1.0 - math.exp(-h1 * t)                          # 1-KM, death censored
    cif = h1 / (h1 + h2) * (1.0 - math.exp(-(h1 + h2) * t))  # true cumulative incidence
    comp = 1.0 - math.exp(-(h1 + h2) * t)                    # stroke-or-death composite
    return naive, cif, comp


def simulate(h1, h2, t, n, seed):
    rng = random.Random(seed)
    events = []  # (time, kind) kind 1 = stroke, 2 = death, 0 = admin censor
    stroke = 0
    comp = 0
    for _ in range(n):
        t1 = rng.expovariate(h1)
        t2 = rng.expovariate(h2)
        m = min(t1, t2)
        if m > t:
            events.append((t, 0))
        elif t1 < t2:
            events.append((t1, 1))
            stroke += 1
            comp += 1
        else:
            events.append((t2, 2))
            comp += 1
    events.sort()
    at_risk = n
    surv = 1.0
    for _, kind in events:
        if kind == 1:
            surv *= (1.0 - 1.0 / at_risk)
        at_risk -= 1
    return 1.0 - surv, stroke / n, comp / n


print('Setup: identical stroke hazard h1=%.2f/yr in both arms; only death hazard differs (A=%.2f, B=%.2f); T=%.0f yr'
      % (H1, H2_A, H2_B, T))
print()
res = {}
for name, h2, seed in (('A (control)', H2_A, 11), ('B (harmful)', H2_B, 12)):
    an = analytic(H1, h2, T)
    sm = simulate(H1, h2, T, N, seed)
    res[name] = (an, sm)
    print('Arm %s' % name)
    print('  naive 1-KM (death censored): analytic %.4f  simulated %.4f' % (an[0], sm[0]))
    print('  cumulative incidence (CIF):  analytic %.4f  simulated %.4f' % (an[1], sm[1]))
    print('  composite stroke-or-death:   analytic %.4f  simulated %.4f' % (an[2], sm[2]))
    print()

a_an, a_sm = res['A (control)']
b_an, b_sm = res['B (harmful)']

naive_diff = b_sm[0] - a_sm[0]
cif_rel = (b_sm[1] - a_sm[1]) / a_sm[1]
comp_rel = (b_sm[2] - a_sm[2]) / a_sm[2]
print('Verdict on harmful arm B vs control A, all labelled "recurrent stroke":')
print('  naive 1-KM difference:     %+.4f (about 0, "no effect")' % naive_diff)
print('  CIF relative change:       %+.1f%% (looks like a large stroke REDUCTION)' % (100 * cif_rel))
print('  composite relative change: %+.1f%% (large HARM)' % (100 * comp_rel))

# Quantitative assertions: the three readings of the undefined endpoint disagree.
assert abs(a_an[0] - b_an[0]) < 1e-12              # naive identical analytically
assert abs(naive_diff) < 0.02                      # and empirically
assert b_an[1] < 0.70 * a_an[1]                    # CIF falls more than 30 percent
assert b_sm[1] < 0.75 * a_sm[1]
assert b_an[2] > 1.5 * a_an[2]                     # composite rises more than 50 percent
assert b_sm[2] > 1.5 * a_sm[2]
print()
print('PROOF: one dataset yields no effect, a ~33%% stroke reduction, or a ~%.0f%% increase in harm,'
      % (100 * comp_rel))
print('depending on an endpoint definition that the spec leaves unstated. A mortality-raising')
print('arm "wins" on CIF-recurrent-stroke. protocol_peer_review has no machine-checkable rule that blocks this.')
