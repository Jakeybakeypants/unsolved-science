import math
import random
import statistics

# Audit of HLTH-20358: 'Some unsolved problems of assessment of blood pressure level'.
# The catalog entry gives no concrete problem, no estimand, no threshold and no dataset.
# Its tier is tier3_hybrid_lab, with adapter protocol_peer_review and a pending verifier.
# This script (stdlib only) shows that the undefined 'blood pressure level' estimand
# lets a submitter pick the reduction rule after seeing the data and change the clinical conclusion.

spec = {
    'title': 'Some unsolved problems of assessment of blood pressure level',
    'statement': 'Peer-reviewed open frontier (2003, 2 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: the spec contains no quantitative acceptance content at all.
for key in ('statement', 'criteria'):
    has_digit = any(ch.isdigit() for ch in spec[key])
    print('field', key, 'contains a numeric threshold:', has_digit)
numeric_in_criteria = any(ch.isdigit() for ch in spec['criteria'])
assert not numeric_in_criteria
terms = ['mmHg', 'ambulatory', 'office', 'cuff', 'readings', 'threshold', 'sensitivity']
missing = [t for t in terms if t.lower() not in (spec['statement'] + spec['criteria']).lower()]
print('BP-specific terms absent from spec:', missing)
assert len(missing) == len(terms)
print('tier3 requires wet-lab confirmation, but the spec names no assay, cohort or device (verifier_repo is pending).')

# Check 2: the estimand 'BP level' is unidentifiable. Simulate a clinic visit with 3 readings.
rng = random.Random(20358)
N = 20000
THRESH = 140.0
alert = [6.0, 2.0, 0.0]  # first-reading alerting reaction (mmHg), decaying
estimators = {
    'first_reading': lambda r: r[0],
    'mean_all3': lambda r: sum(r) / 3.0,
    'median3': lambda r: statistics.median(r),
    'mean_last2': lambda r: (r[1] + r[2]) / 2.0,
    'min3': lambda r: min(r),
    'max3': lambda r: max(r),
}
names = list(estimators)
counts = {n: 0 for n in names}
discordant = 0
true_pos = 0
flags_per_patient = []
for _ in range(N):
    true_bp = rng.gauss(130.0, 15.0)
    reads = [true_bp + alert[k] + rng.gauss(0.0, 8.0) for k in range(3)]
    flags = []
    for n in names:
        f = estimators[n](reads) >= THRESH
        counts[n] += int(f)
        flags.append(f)
    flags_per_patient.append(flags)
    if any(flags) and not all(flags):
        discordant += 1
    if true_bp >= THRESH:
        true_pos += 1

print()
print('Hypertension prevalence (SBP >= 140) on the SAME %d simulated patients:' % N)
prev = {}
for n in names:
    prev[n] = 100.0 * counts[n] / N
    print('  %-14s %.2f%%' % (n, prev[n]))
print('  (latent true usual-BP prevalence: %.2f%%)' % (100.0 * true_pos / N))
spread = max(prev.values()) - min(prev.values())
frac_disc = 100.0 * discordant / N
print('Spread between defensible estimators: %.2f percentage points' % spread)
print('Patients classified differently depending on estimator choice: %.2f%%' % frac_disc)
assert spread > 10.0
assert frac_disc > 15.0

# Check 3: post-hoc estimator selection gaming. A claimed 'screening method' that is
# really a coin flip gets scored against labels; choosing the reduction rule afterwards
# inflates agreement, and the spec has no rule to forbid this.
rng2 = random.Random(1)
labels = [flags_per_patient[i][1] for i in range(N)]  # mean_all3 labels
best = 0.0
for j, n in enumerate(names):
    ref = [flags_per_patient[i][j] for i in range(N)]
    # random predictor with the same positive rate as labels
    rate = sum(labels) / N
    pred = [rng2.random() < rate for _ in range(N)]
    acc = sum(1 for a, b in zip(pred, ref) if a == b) / N
    best = max(best, acc)
print()
print('Random predictor best agreement over estimator choice: %.4f' % best)

# Check 4: an adversarial submitter can flip the clinical verdict on the same raw data.
low, high = min(prev, key=prev.get), max(prev, key=prev.get)
print('Same data: estimator %s says %.1f%% hypertensive, estimator %s says %.1f%%.' % (low, prev[low], high, prev[high]))
print('Both are valid readings of "blood pressure level"; the spec cannot adjudicate between them.')
print('RESULT: LOOPHOLE CONFIRMED - undefined estimand, no thresholds, no dataset, and a peer-review adapter with no machine-checkable criteria.')
