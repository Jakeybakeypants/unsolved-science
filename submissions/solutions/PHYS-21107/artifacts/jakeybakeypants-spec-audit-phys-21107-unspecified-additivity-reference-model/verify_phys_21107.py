import math

# PHYS-21107: 'Additivity and Interactions in Ecotoxicity of Pollutant Mixtures'.
# The spec asks to 'objectively beat the public baseline' in a fixed-seed benchmark,
# but defines no baseline, no reference model for 'additivity', and no deviation metric.
# The literature has two non-equivalent null models: Concentration Addition (CA) and
# Independent Action (IA). We show the synergy/antagonism label flips with the choice.
# Pure stdlib (math only).

EC50 = [1.0, 1.0]
SLOPE = [1.0, 4.0]   # compound A shallow, compound B steep
TOL = 0.05           # arbitrary effect-scale tolerance (also unspecified in the spec)

def effect(c, ec50, n):
    return c**n / (ec50**n + c**n)

def ec_x(x, ec50, n):
    return ec50 * (x / (1 - x)) ** (1.0 / n)

def ia(concs):
    prod = 1.0
    for c, e, n in zip(concs, EC50, SLOPE):
        prod *= 1 - effect(c, e, n)
    return 1 - prod

def bisect(f, lo, hi, iters=200):
    flo = f(lo)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return 0.5 * (lo + hi)

def ca(concs):
    # Solve sum_i c_i / EC_x,i = 1 for the mixture effect level x (monotone in x)
    f = lambda x: sum(c / ec_x(x, e, n) for c, e, n in zip(concs, EC50, SLOPE)) - 1.0
    return bisect(f, 1e-12, 1 - 1e-12)

def label(obs, pred):
    d = obs - pred
    return 'synergism' if d > TOL else ('antagonism' if d < -TOL else 'additive')

fractions = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
rows = []
flips = 0
max_gap = 0.0
for p in fractions:
    concs = [p, 1 - p]
    e_ca, e_ia = ca(concs), ia(concs)
    gap = abs(e_ca - e_ia)
    max_gap = max(max_gap, gap)
    # Synthetic truth EXACTLY non-interacting under IA, judged against the CA null
    l_ia_truth_vs_ca = label(e_ia, e_ca)
    # Synthetic truth EXACTLY non-interacting under CA, judged against the IA null
    l_ca_truth_vs_ia = label(e_ca, e_ia)
    if l_ia_truth_vs_ca != 'additive' or l_ca_truth_vs_ia != 'additive':
        flips += 1
    rows.append((p, e_ca, e_ia, l_ia_truth_vs_ca, l_ca_truth_vs_ia))

print('Mixture A(EC50=1,slope=1)+B(EC50=1,slope=4), total conc = 1.0')
print('fracA | CA effect | IA effect | IA-truth judged vs CA | CA-truth judged vs IA')
for p, a, b, l1, l2 in rows:
    print(f'{p:5.1f} | {a:9.4f} | {b:9.4f} | {l1:21s} | {l2}')
print()
print(f'Max |CA - IA| effect gap: {max_gap:.4f} (tolerance {TOL})')
print(f'{flips}/{len(fractions)} mixtures: a system with ZERO true interaction is labelled '
      f'synergistic/antagonistic purely by choice of reference model.')

# Metric gaming: a solver picks whichever null model gives the desired label post hoc.
multi = 0
for p in fractions:
    concs = [p, 1 - p]
    obs = ia(concs)
    labels = {label(obs, ca(concs)), label(obs, ia(concs))}
    if len(labels) > 1:
        multi += 1
print(f'Post-hoc reference choice can produce >=2 different conclusions on {multi}/{len(fractions)} mixtures.')
assert flips >= 5 and max_gap > 0.1
print('LOOPHOLE CONFIRMED: additivity/interaction claim is undefined without a mandated reference model.')
