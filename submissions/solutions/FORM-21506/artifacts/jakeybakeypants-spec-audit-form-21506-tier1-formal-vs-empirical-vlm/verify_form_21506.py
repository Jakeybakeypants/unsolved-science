import math
import random

# Stdlib-only demo (no numpy) for FORM-21506 spec audit.
# FORM-21506 = 'Driving with InternVL' (arXiv:2412.07247), an empirical VLM challenge report
# (DriveLM-nuScenes language track). Catalog tags it tier1_formal / exact_numeric_verifier with
# 'Lean/Coq proof or exact numeric verification with zero approximation'.
# No theorem or exact target exists. The only quantities are lexical/GPT-judged scores on a
# finite benchmark.

def tok(s):
    return s.lower().replace('.', '').replace(',', '').split()

def lcs(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a)):
        for j in range(len(b)):
            if a[i] == b[j]:
                dp[i + 1][j + 1] = dp[i][j] + 1
            else:
                dp[i + 1][j + 1] = max(dp[i][j + 1], dp[i + 1][j])
    return dp[-1][-1]

def rouge_l(pred, ref):
    p, r = tok(pred), tok(ref)
    l = lcs(p, r)
    if l == 0:
        return 0.0
    prec, rec = l / len(p), l / len(r)
    return 2 * prec * rec / (prec + rec)

# ---- Part 1: lexical metric conflates opposite meaning with correctness ----
ref = 'The ego vehicle should brake'
opposite = 'The ego vehicle should not brake'
correct_paraphrase = 'Decelerate and come to a halt'
s_opp = rouge_l(opposite, ref)
s_par = rouge_l(correct_paraphrase, ref)
print('ROUGE-L(opposite-meaning answer)   = %.4f' % s_opp)
print('ROUGE-L(semantically correct para) = %.4f' % s_par)
assert s_opp > 0.9 and s_par < 0.2

# ---- Part 2: blind constant template (zero perception) on templated QA ----
rng = random.Random(0)
actions = ['keep going at the same speed', 'brake', 'turn left', 'turn right', 'stop']
paraph = {'keep going at the same speed': 'maintain current velocity',
          'brake': 'decelerate', 'turn left': 'steer leftward',
          'turn right': 'steer rightward', 'stop': 'come to a halt'}
objs = ['car', 'pedestrian', 'truck', 'cyclist', 'barrier']
poss = ['ahead', 'on the left', 'on the right', 'behind']
refs, grounded = [], []
for _ in range(300):
    a, o, p = rng.choice(actions), rng.choice(objs), rng.choice(poss)
    refs.append('The ego vehicle should %s because there is a %s %s.' % (a, o, p))
    grounded.append('Ego car ought to %s owing to a %s %s.' % (paraph[a], o, p))
blind = 'The ego vehicle should keep going at the same speed because there is a car ahead.'
blind_scores = [rouge_l(blind, r) for r in refs]
gr_scores = [rouge_l(g, r) for g, r in zip(grounded, refs)]
mb = sum(blind_scores) / len(refs)
mg = sum(gr_scores) / len(refs)
print('Blind constant template mean ROUGE-L        = %.4f' % mb)
print('Fully correct, reworded answers mean ROUGE-L = %.4f' % mg)
assert mb > mg and mb > 0.5

# ---- Part 3: 'zero approximation' exact equality is not identifiable for float metrics ----
vals = [s for s in blind_scores + gr_scores] * 5
sums = set()
for k in range(30):
    v = vals[:]
    random.Random(k).shuffle(v)
    s = 0.0
    for x in v:
        s += x
    sums.add(s)
sums.add(math.fsum(vals))
print('Distinct float aggregates of IDENTICAL per-sample scores (order only): %d' % len(sums))
print('spread = %.3e' % (max(sums) - min(sums)))
assert len(sums) > 1

print('CONCLUSION: no formal/exact target exists; metrics are lexical, gameable, and exact-zero-approx equality is ill-posed.')
