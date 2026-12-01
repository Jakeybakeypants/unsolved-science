import random

N = 500
PREV = 0.10
FIXED_SEED = 20082


def make_cohort(seed):
    """Synthetic 'EMR' cohort: 8 binary features, label is pure noise (no signal)."""
    r = random.Random(seed)
    rows = []
    for i in range(N):
        x = [r.randint(0, 1) for _ in range(8)]
        y = 1 if r.random() < PREV else 0
        rows.append((i, x, y))
    return rows


def accuracy(pred, rows):
    return sum(1 for (i, x, y) in rows if pred(i, x) == y) / len(rows)


def recall(pred, rows):
    pos = [(i, x, y) for (i, x, y) in rows if y == 1]
    return sum(1 for (i, x, y) in pos if pred(i, x) == 1) / max(1, len(pos))


# The spec names no task, no data, no metric and no baseline.
# So we pick the most natural 'public baseline' (majority class).
baseline = lambda i, x: 0

# Exploit 1: memorise the fixed-seed benchmark (contributor_local compute, known seed).
fixed = make_cohort(FIXED_SEED)
table = {i: y for (i, x, y) in fixed}
cheater = lambda i, x: table.get(i, 0)

print('=== Exploit 1: fixed-seed memorisation (labels are pure noise) ===')
b_fixed = accuracy(baseline, fixed)
c_fixed = accuracy(cheater, fixed)
print('fixed seed  baseline acc = %.3f   memoriser acc = %.3f' % (b_fixed, c_fixed))

seeds = range(1, 51)
b_fresh = sum(accuracy(baseline, make_cohort(s)) for s in seeds) / 50
c_fresh = sum(accuracy(cheater, make_cohort(s)) for s in seeds) / 50
print('fresh seeds baseline acc = %.3f   memoriser acc = %.3f (mean of 50)' % (b_fresh, c_fresh))
assert c_fixed == 1.0 and c_fixed > b_fixed
assert c_fresh < b_fresh
print('=> memoriser objectively BEATS the baseline on the fixed seed with zero '
      'real knowledge, and is WORSE than baseline on any other cohort.')

# Exploit 2: unspecified metric flips which method wins.
all_pos = lambda i, x: 1
print()
print('=== Exploit 2: unspecified metric flips the ranking ===')
for name, f in (('majority(0)', baseline), ('all-positive', all_pos)):
    print('%-13s acc = %.3f  recall = %.3f' % (name, accuracy(f, fixed), recall(f, fixed)))
acc_winner = 'majority(0)' if accuracy(baseline, fixed) > accuracy(all_pos, fixed) else 'all-positive'
rec_winner = 'majority(0)' if recall(baseline, fixed) > recall(all_pos, fixed) else 'all-positive'
print('winner by accuracy:', acc_winner, '| winner by recall:', rec_winner)
assert acc_winner != rec_winner
print('=> "objectively beating the public baseline" is undefined: the same two '
      'predictors swap rank depending on the unstated metric.')

print()
print('PROOF COMPLETE: HLTH-20082 verification is gameable and under-specified.')
