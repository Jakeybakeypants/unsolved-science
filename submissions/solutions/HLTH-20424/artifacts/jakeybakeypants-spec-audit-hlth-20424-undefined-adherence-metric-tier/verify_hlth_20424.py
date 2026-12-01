import sys

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20424 asks about 'treatment non-adherence amongst schizoaffective bipolar patients',
# but the spec never defines the observable: MPR (capped or not), PDC, pill count,
# self-report, serum level, or the adherence threshold. Dispensing-based metrics
# also do not measure ingestion.

N = 360
SUP = 30

def starts(interval):
    return list(range(0, N, interval))

def mpr_uncapped(st):
    return len(st) * SUP / N

def mpr_capped(st):
    return min(1.0, mpr_uncapped(st))

def pdc(st):
    covered = set()
    nxt = 0
    for s in st:
        b = max(s, nxt)
        e = b + SUP
        for d in range(b, min(e, N)):
            covered.add(d)
        nxt = e
    return len(covered) / N

# Patient archetypes (deterministic refill histories, 30-day fills over 360 days)
X = starts(25)   # early refiller / stockpiler
Y = starts(36)   # steady, small gaps
Z = starts(45)   # large gaps

for name, st in (('X', X), ('Y', Y), ('Z', Z)):
    print(name, 'fills=%d' % len(st), 'MPR_unc=%.4f' % mpr_uncapped(st),
          'MPR_cap=%.4f' % mpr_capped(st), 'PDC=%.4f' % pdc(st))

# Cohort 1: 30% X + 70% Z.   Cohort 2: 100% Y.
c1 = [(0.3, X), (0.7, Z)]
c2 = [(1.0, Y)]

def mean(c, f):
    return sum(w * f(s) for w, s in c)

def frac_adherent(c, f, thr):
    return sum(w for w, s in c if f(s) >= thr)

m1u, m2u = mean(c1, mpr_uncapped), mean(c2, mpr_uncapped)
m1c, m2c = mean(c1, mpr_capped), mean(c2, mpr_capped)
p1, p2 = mean(c1, pdc), mean(c2, pdc)
f1, f2 = frac_adherent(c1, pdc, 0.8), frac_adherent(c2, pdc, 0.8)

print('\nMean uncapped MPR: cohort1=%.4f cohort2=%.4f -> cohort1 better: %s' % (m1u, m2u, m1u > m2u))
print('Mean capped MPR  : cohort1=%.4f cohort2=%.4f -> cohort1 better: %s' % (m1c, m2c, m1c > m2c))
print('Mean PDC         : cohort1=%.4f cohort2=%.4f -> cohort1 better: %s' % (p1, p2, p1 > p2))
print('Frac PDC>=0.8    : cohort1=%.2f cohort2=%.2f' % (f1, f2))

# The same two cohorts are ranked in opposite directions depending on the unstated metric
assert m1u > m2u
assert m1c < m2c
assert f1 < f2
print('RANKING REVERSAL: uncapped MPR prefers cohort1; capped MPR / PDC / PDC-threshold prefer cohort2.')

# Threshold sensitivity: the headline 'non-adherence rate' of cohort 2 flips from 0% to 100%
for thr in (0.80, 0.85):
    fa = frac_adherent(c2, pdc, thr)
    print('cohort2 non-adherence rate at PDC threshold %.2f = %.0f%%' % (thr, 100 * (1 - fa)))
assert frac_adherent(c2, pdc, 0.80) == 1.0 and frac_adherent(c2, pdc, 0.85) == 0.0

# Dispensing vs ingestion: perfect refills but only half of doses taken
refill_only = {'MPR': 1.0, 'ingested_fraction': 0.5}
true_good = {'MPR': 0.85, 'ingested_fraction': 0.85}
print('\nDispensing-only ranking prefers refill_only: %s' % (refill_only['MPR'] > true_good['MPR']))
print('True ingestion ranking prefers refill_only: %s' % (refill_only['ingested_fraction'] > true_good['ingested_fraction']))
assert (refill_only['MPR'] > true_good['MPR']) != (refill_only['ingested_fraction'] > true_good['ingested_fraction'])

print('\nCONCLUSION: the spec fixes no adherence observable, threshold, or population definition,')
print('so any intervention claim can be made to win or lose by choosing the metric.')
print('The criteria also allow "expert review" in place of lab confirmation, and the verifier is pending.')
sys.exit(0)
