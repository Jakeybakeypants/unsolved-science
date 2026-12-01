import math
import itertools

criteria = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
statement = 'Peer-reviewed open frontier (2016, 29 citations) in Medicine & Clinical Sciences > Psychiatry & Mental Health. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
title = 'Responding to the Grand Challenge to End Homelessness: The National Homelessness Social Work Initiative'

print('=== A. Mechanical content check of the spec text ===')
digits = sum(ch.isdigit() for ch in criteria)
print('numeric characters in verification.criteria:', digits)
words = criteria.lower().replace('.', ' ').replace(',', ' ').split()
missing = [k for k in ['threshold', 'metric', 'endpoint', 'population', 'cohort', 'sample', 'effect', 'baseline', 'definition'] if k not in words]
print('required spec terms absent from criteria:', missing)
print('statement names any problem/quantity from the title?', any(w in statement.lower() for w in ['homeless', 'housing', 'social work']))
assert digits == 0 and len(missing) == 9

print()
print('=== B. Stage-2 disjunction lets the lab stage of a tier3_hybrid_lab problem be skipped ===')
stage1 = True  # a script that prints a constant is trivially 'reproducible'
count = 0
for lab, expert in itertools.product([False, True], repeat=2):
    ok = stage1 and (lab or expert)
    count += ok
    print('lab_confirmation=%-5s expert_review=%-5s -> PASS=%s' % (lab, expert, ok))
assert stage1 and (False or True)
print('combos passing: %d/4, including the one with NO experimental lab work' % count)

print()
print('=== C. Unidentifiable acceptance rule for the expert-review stage ===')
n = 5
p = 0.5  # chance one reviewer approves a vacuous submission that only restates the title
probs = []
for k in range(1, n + 1):
    pr = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))
    probs.append(pr)
    print('quorum k=%d of n=%d reviewers: P(vacuous submission passes)=%.5f' % (k, n, pr))
spread = max(probs) - min(probs)
print('pass-probability spread across unspecified quorum choices: %.5f' % spread)
assert spread > 0.9

print()
print('=== D. Undefined success observable: "end homelessness" is not operationalised ===')
# Illustrative stock model (constants are assumptions, not data): 100000 people,
# 60000 literally homeless (declining 30%/yr after interventions) and 40000 doubled-up (unchanged).
H0, D0, decay = 60000.0, 40000.0, 0.7
init = H0 + D0
thresh = 0.05 * init

def first_year(pred, horizon=15):
    for t in range(horizon + 1):
        if pred(H0 * decay ** t, D0):
            return t
    return None

narrow = first_year(lambda h, d: h < thresh)
broad = first_year(lambda h, d: h + d < thresh)
zero = first_year(lambda h, d: h + d == 0)
print('year goal met, narrow definition (literal homeless < 5%% of initial): %s' % narrow)
print('year goal met, broad definition (incl. doubled-up < 5%% of initial): %s' % broad)
print('year goal met, strict zero: %s' % zero)
relabel_drop = D0 / init
print('pure relabel (drop doubled-up from the definition) cuts the count by %.0f%% at year 0 with 0 people housed' % (100 * relabel_drop))
assert narrow == 7 and broad is None and zero is None

print()
print('=== Conclusion ===')
print('Spec gives no problem, observable, threshold, reviewer quorum, or mandatory lab step; every outcome is selectable by the verifier or the submitter.')
print('VERDICT: loophole confirmed (tier/adapter/criteria mismatch + unidentifiable acceptance rule)')
