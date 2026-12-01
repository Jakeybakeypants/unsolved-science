import math
import itertools

# Stdlib only. Quantifies why SOC-20309's verification block (tier3_hybrid_lab / protocol_peer_review,
# criteria 'in-silico screening followed by lab confirmation OR expert review') is not an identifiable acceptance test.

def reproducible(fn):
    return fn() == fn()

# --- Part A: stage 1 'reproducible in-silico screening' has no observable, so it is vacuous ---
def script_claim_positive():
    return 'screen_passed'   # claims human-robot teaming improves performance

def script_claim_negative():
    return 'screen_passed'   # claims the exact opposite; constant output, no data, no model

stage1_pos = reproducible(script_claim_positive)
stage1_neg = reproducible(script_claim_negative)
print('A) stage-1 passes for claim and its negation:', stage1_pos, stage1_neg)
assert stage1_pos and stage1_neg

# --- Part B: stage 2 'lab confirmation OR expert review' ---
# A Social Sciences / Strategic Management (Ergonomics journal) problem has no wet-lab assay,
# so the lab disjunct is unavailable and stage 2 collapses to unconstrained expert review.
rows = []
for lab_possible in (False,):
    for lab_result in (False,):
        for expert in (True, False):
            rows.append((lab_possible, expert, (lab_possible and lab_result) or expert))
print('B) stage2 = lab OR expert, lab unavailable ->', [(e, r) for _, e, r in rows])
assert all(r == e for _, e, r in rows)

# --- Part C: unspecified quorum rule changes false-accept rate by orders of magnitude ---
def tail(n, p, k):
    return sum(math.comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k, n + 1))

n, p = 5, 0.15   # 5 reviewers, each wrongly approves a null/garbage submission w.p. 0.15
rules = {'any_one_approves (literal OR)': 1, 'majority (3 of 5)': 3, 'unanimous (5 of 5)': 5}
far = {}
for name, k in rules.items():
    far[name] = tail(n, p, k)
    print('C) %-30s false-accept prob = %.6f' % (name, far[name]))
ratio = far['any_one_approves (literal OR)'] / far['unanimous (5 of 5)']
print('   ratio any-one / unanimous = %.0f' % ratio)
assert ratio > 5000

# --- Part D: reviewer shopping (panel not fixed or randomized by spec) ---
pool = [0.02 + 0.58 * i / 19 for i in range(20)]   # heterogeneous leniency, 20 candidate reviewers

def maj_accept(ps):
    dp = [1.0]
    for q in ps:
        new = [0.0] * (len(dp) + 1)
        for j, v in enumerate(dp):
            new[j] += v * (1 - q)
            new[j + 1] += v * q
        dp = new
    m = len(ps) // 2 + 1
    return sum(dp[m:])

all_panels = [maj_accept([pool[i] for i in c]) for c in itertools.combinations(range(20), 5)]
random_avg = sum(all_panels) / len(all_panels)
chosen = maj_accept(sorted(pool)[-5:])
print('D) majority false-accept: random panel avg = %.4f, submitter-chosen lenient panel = %.4f, x%.1f' % (random_avg, chosen, chosen / random_avg))
assert chosen > 2 * random_avg

print('RESULT: no threshold, quorum, panel selection rule, or observable is specified; a null claim can be accepted with probability from ~%.1e to ~%.2f depending on reading.' % (far['unanimous (5 of 5)'], far['any_one_approves (literal OR)']))
