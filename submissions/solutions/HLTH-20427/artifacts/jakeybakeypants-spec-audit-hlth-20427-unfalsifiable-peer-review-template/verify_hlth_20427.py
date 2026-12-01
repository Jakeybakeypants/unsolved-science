import math
import random
from itertools import product

SPEC_TITLE = 'Specific features of strategy of treatment of acute cholecystitis under conditions of multifield hospitals: unsolved problems'
STATEMENT = 'Peer-reviewed open frontier (2010, 0 citations) in Medicine & Clinical Sciences > Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
CRITERIA = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
VERIFIER_REPO = 'verifiers/pending/hlth-20427'

# ---------------------------------------------------------------
# Part 1: the statement/criteria contain no concrete, checkable content
# ---------------------------------------------------------------
terms = ['cholecystitis', 'cholecystectomy', 'mortality', 'morbidity', 'complication',
         'conversion', 'days', 'hours', 'tokyo', 'guideline', 'drainage', 'endpoint',
         'threshold', 'p-value', 'sample size', 'odds', 'hazard', 'timing', 'early', 'delayed']
hits_stmt = [t for t in terms if t in STATEMENT.lower()]
hits_crit = [t for t in terms if t in CRITERIA.lower()]
digits_in_criteria = sum(ch.isdigit() for ch in CRITERIA)
print('Part 1: content audit')
print('  clinical/endpoint terms in statement :', hits_stmt)
print('  clinical/endpoint terms in criteria  :', hits_crit)
print('  numeric characters in criteria       :', digits_in_criteria)
print('  verifier repo is a placeholder       :', VERIFIER_REPO.startswith('verifiers/pending'))
assert not hits_stmt and not hits_crit and digits_in_criteria == 0
assert VERIFIER_REPO.startswith('verifiers/pending')

# ---------------------------------------------------------------
# Part 2: tier3_hybrid_lab does not actually require a lab stage
# ---------------------------------------------------------------
def criteria_pass(screening, lab, expert):
    # literal reading: screening followed by (lab confirmation OR expert review)
    return screening and (lab or expert)

print('Part 2: truth table of the literal criteria (screening, lab, expert)')
no_lab_passes = 0
for s, l, e in product([False, True], repeat=3):
    ok = criteria_pass(s, l, e)
    print('  ', (s, l, e), '->', ok)
    if ok and not l:
        no_lab_passes += 1
print('  passing combinations with NO lab confirmation:', no_lab_passes)
assert no_lab_passes >= 1
# 'screening' has no metric, so it is a free boolean the submitter sets to True.

# ---------------------------------------------------------------
# Part 3: no prespecified endpoint -> 'screening' succeeds on pure noise,
#         and opposite conclusions both pass.
# Null world: early vs delayed cholecystectomy have IDENTICAL outcome
# distributions. The submitter may pick any of K outcomes post hoc.
# ---------------------------------------------------------------
rng = random.Random(20427)
N_TRIALS = 1500
K = 10          # candidate endpoints (stay, complications, cost, conversion, etc.)
N = 30          # patients per arm
CRIT = 2.002    # two-sided 5% t critical value, 58 df

def tstat(a, b):
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    return (ma - mb) / math.sqrt(va / len(a) + vb / len(b))

any_sig = 0
favor_early = 0
favor_delayed = 0
both_dirs = 0
for _ in range(N_TRIALS):
    ts = []
    for _k in range(K):
        early = [rng.gauss(0, 1) for _i in range(N)]
        delayed = [rng.gauss(0, 1) for _i in range(N)]
        ts.append(tstat(early, delayed))
    # lower outcome value = better (e.g. fewer complications)
    e_better = any(t < -CRIT for t in ts)
    d_better = any(t > CRIT for t in ts)
    any_sig += (e_better or d_better)
    favor_early += e_better
    favor_delayed += d_better
    both_dirs += (e_better and d_better)

frac = any_sig / N_TRIALS
theory = 1 - 0.95 ** K
print('Part 3: null simulation (no true effect), %d trials, K=%d endpoints, n=%d/arm' % (N_TRIALS, K, N))
print('  trials with >=1 nominally significant endpoint: %.3f (theory ~%.3f vs nominal 0.05)' % (frac, theory))
print('  trials where a significant EARLY-is-better endpoint exists  :', favor_early)
print('  trials where a significant DELAYED-is-better endpoint exists:', favor_delayed)
print('  trials where BOTH contradictory claims are available        :', both_dirs)
assert frac > 0.3
assert favor_early > 0 and favor_delayed > 0 and both_dirs > 0

# seed hunting: how many random tries until a pure-noise 'finding' appears
def tries_until_hit(seed):
    r = random.Random(seed)
    n = 0
    while True:
        n += 1
        a = [r.gauss(0, 1) for _i in range(N)]
        b = [r.gauss(0, 1) for _i in range(N)]
        if abs(tstat(a, b)) > CRIT:
            return n

hunts = [tries_until_hit(s) for s in range(200)]
print('  mean tries to get a spurious significant result with one endpoint: %.1f (theory 20)' % (sum(hunts) / len(hunts)))
assert sum(hunts) / len(hunts) < 40

print('PROOF: criteria define no endpoint/threshold/population, make the lab stage optional,'
      ' and any noise-mined screening plus an unspecified expert review satisfies them.')
