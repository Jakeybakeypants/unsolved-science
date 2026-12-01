import math

# Spec of LIFE-20038 (verification block copied from the catalog)
spec = {
    'title': 'Varroa destructor Anderson and Trueman (Acarina Varroidae): recent advances and open problems [Apis mellifera L.]',
    'statement': 'Peer-reviewed open frontier (2005, 0 citations) in Agricultural Sciences > Pest Management & Entomology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20038',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== Part 1: structural checks on the spec text ===')
has_digit = any(ch.isdigit() for ch in spec['criteria'])
print('criteria contains any numeric threshold/effect size:', has_digit)
obs_words = ['mites per', 'infestation', 'colony loss', 'survival', 'efficacy', 'percent', 'per 100']
named = [w for w in obs_words if w in (spec['criteria'] + spec['statement']).lower()]
print('named observables in statement/criteria:', named)
print('verifier is pending (no executable stage-1):', 'pending' in spec['verifier_repo'])
print('adapter is peer review but criteria promise reproducible in-silico stage:',
      spec['adapter'] == 'protocol_peer_review' and 'in-silico' in spec['criteria'])
print('statement is generic template (no concrete question):', 'Ready for anti-loophole formalization' in spec['statement'])
assert not has_digit and not named

print()
print('=== Part 2: the unspecified observable decides pass/fail ===')
# Two-compartment Varroa model: phoretic mites P (on adult bees), brood mites Bm.
# k = daily brood-invasion rate (what a brood-targeting or brood-trapping intervention changes),
# m = phoretic mortality, a = 1/12 (capped-brood emergence rate), offspring factor 2.5 mites
# returning to the phoretic pool per foundress.
def simulate(k, days=150.0, dt=0.1, m=0.02, a=1.0 / 12.0, f=2.5, P0=500.0, B0=0.0):
    P, B = P0, B0
    snap = {}
    steps = int(round(days / dt))
    for i in range(1, steps + 1):
        dP = -(k + m) * P + f * a * B
        dB = k * P - a * B
        P += dt * dP
        B += dt * dB
        t = i * dt
        if abs(t - 20.0) < 1e-9:
            snap[20] = (P, B)
    snap[150] = (P, B)
    return snap

control = simulate(0.05)
treated = simulate(0.12)

def observables(snap):
    P, B = snap[150]
    tot = P + B
    return {
        'total mites per colony (day150)': tot,
        'fraction of mites phoretic (day150)': P / tot,
    }

oc = observables(control)
ot = observables(treated)
P20c = control[20][0]
P20t = treated[20][0]
oc['phoretic mites per colony (day20)'] = P20c
ot['phoretic mites per colony (day20)'] = P20t

verdicts = {}
for key in oc:
    c, t = oc[key], ot[key]
    rel = (t - c) / c * 100.0
    verdicts[key] = 'IMPROVED' if t < c else 'WORSENED'
    print(f'{key:40s} control={c:12.4f} treated={t:12.4f} change={rel:+8.1f}%  -> {verdicts[key]} (lower is better)')

lam = {}
for name, k in (('control', 0.05), ('treated', 0.12)):
    m, a, f = 0.02, 1.0 / 12.0, 2.5
    b = k + m + a
    c0 = (k + m) * a - f * a * k
    lam[name] = (-b + math.sqrt(b * b - 4 * c0)) / 2.0
print('analytic mite growth rate per day: control=%.4f treated=%.4f' % (lam['control'], lam['treated']))

assert verdicts['fraction of mites phoretic (day150)'] == 'IMPROVED'
assert verdicts['total mites per colony (day150)'] == 'WORSENED'
assert lam['treated'] > lam['control']
print()
print('RESULT: the same intervention is IMPROVED under a phoretic-fraction / early phoretic-load observable')
print('and WORSENED under total colony mite load. LIFE-20038 names no observable, endpoint, threshold,')
print('or baseline, and its verifier is pending/peer-review, so either verdict can be defended and nothing is falsifiable.')
