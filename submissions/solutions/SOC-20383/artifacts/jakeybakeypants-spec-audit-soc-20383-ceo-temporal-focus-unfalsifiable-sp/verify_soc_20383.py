import math
import random

# Pure-stdlib reproduction (no numpy/scipy needed).

SPEC = {
    'id': 'SOC-20383',
    'title': 'The time for the future is now: CEO temporal focus and firms identification and interpretation of grand challenges - water scarcity',
    'domain': 'Social Sciences',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def corr(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def pval(r, n):
    z = math.atanh(r) * math.sqrt(n - 3)
    return math.erfc(abs(z) / math.sqrt(2))


print('=== Part 1: criteria contain no checkable quantity ===')
crit = SPEC['criteria']
digits = sum(ch.isdigit() for ch in crit)
needed = ['threshold', 'dataset', 'metric', 'effect size', 'p-value', 'sample', 'CEO', 'water',
          'temporal focus', 'grand challenge', 'operationalization']
missing = [w for w in needed if w.lower() not in crit.lower()]
print('digits in criteria:', digits)
print('required-for-verification terms absent:', missing)
print('tier says lab confirmation, but the study is archival/survey management research:')
print('  tier =', SPEC['tier'], '| adapter =', SPEC['adapter'], '| domain =', SPEC['domain'])
assert digits == 0 and len(missing) == len(needed)

print()
print('=== Part 2: identifiability - same observable, opposite causal claims ===')
rng = random.Random(20383)
r = 0.3
N = 20000
# Model A: CEO future focus F causally drives grand-challenge interpretation I (effect = r)
Fa, Ia = [], []
for _ in range(N):
    f = rng.gauss(0, 1)
    e = rng.gauss(0, 1)
    Fa.append(f)
    Ia.append(r * f + math.sqrt(1 - r * r) * e)
# Model B: pure confound U (e.g. firm water exposure / industry); F has NO causal effect on I
Fb, Ib = [], []
for _ in range(N):
    u = rng.gauss(0, 1)
    Fb.append(math.sqrt(r) * u + math.sqrt(1 - r) * rng.gauss(0, 1))
    Ib.append(math.sqrt(r) * u + math.sqrt(1 - r) * rng.gauss(0, 1))
ca = corr(Fa, Ia)
cb = corr(Fb, Ib)
print('analytic corr(F,I): model A (causal) = %.3f, model B (confounded, true causal effect 0) = %.3f' % (r, r))
print('empirical corr(F,I): A = %.3f, B = %.3f' % (ca, cb))
assert abs(ca - cb) < 0.03
print('Observable association is indistinguishable, yet true causal effect is 0.30 vs 0.00.')

print()
print('=== Part 3: forking paths - null effect passes under unconstrained operationalization ===')
sims = 400
n = 60
K = 20  # plausible ways to operationalize temporal focus (LIWC future words, letter length, tense ratios, etc.)
rng = random.Random(1)
hit_any = 0
hit_one = 0
for _ in range(sims):
    y = [rng.gauss(0, 1) for _ in range(n)]  # grand-challenge identification score, truly unrelated to focus
    ps = []
    for _k in range(K):
        x = [rng.gauss(0, 1) for _ in range(n)]
        ps.append(pval(corr(x, y), n))
    if ps[0] < 0.05:
        hit_one += 1
    if min(ps) < 0.05:
        hit_any += 1
fa = hit_any / sims
fo = hit_one / sims
print('pre-specified single measure false-positive rate: %.3f' % fo)
print('best-of-%d measures false-positive rate        : %.3f (theory %.3f)' % (K, fa, 1 - 0.95 ** K))
assert fo < 0.12 and fa > 0.5
print()
print('PROOF: criteria are non-quantitative, the tier requires lab confirmation that cannot exist for this problem,')
print('observational association cannot identify the causal claim, and with no fixed measure a null result is')
print('declared significant in about %d%% of runs.' % round(100 * fa))
