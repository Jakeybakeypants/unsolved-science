import math
import random

# Pure-stdlib demonstration (no numpy needed).
# LIFE-20229: 'Strategies and open questions in solid-phase protein chemical synthesis'
# verification: tier3_hybrid_lab / protocol_peer_review, criteria =
# 'Two-stage validation: reproducible in-silico / analytical screening followed by
#  experimental lab confirmation or expert review.'
# The spec defines no target protein, no yield/purity metric, no threshold, no seed policy,
# and stage 2 is a disjunction (lab OR expert review).

N = 70            # residues in a hypothetical synthetic protein
M = N - 1         # coupling steps
E = 0.985         # mean per-step coupling efficiency

# ---- 1. Metric conflation: one crude product, three 'yields' ----
full_length = E ** M                                   # molar fraction of correct product
one_del = M * E ** (M - 1) * (1 - E)                   # n-1 deletion peptides
main_peak_purity = full_length + one_del               # n-1 deletions co-elute with target
recovery = 0.15                                        # fraction of target kept when pooling a narrow HPLC cut
isolated_yield = full_length * recovery
pooled_purity = 0.98

print('N-residue chain:', N, ' per-step efficiency:', E)
print('true full-length molar fraction (crude): %.3f' % full_length)
print('HPLC main-peak purity (n-1 co-elution) : %.3f' % main_peak_purity)
print('purity of narrow pooled fraction        : %.3f' % pooled_purity)
print('isolated yield of that fraction         : %.3f' % isolated_yield)

THRESH = 0.70
claims = {
    'crude main-peak purity >= 0.70': main_peak_purity >= THRESH,
    'pooled purity >= 0.70': pooled_purity >= THRESH,
    'full-length molar yield >= 0.70': full_length >= THRESH,
    'isolated yield >= 0.70': isolated_yield >= THRESH,
}
for k, v in claims.items():
    print('  %-36s -> %s' % (k, 'PASS' if v else 'FAIL'))
assert claims['crude main-peak purity >= 0.70'] and claims['pooled purity >= 0.70']
assert not claims['full-length molar yield >= 0.70'] and not claims['isolated yield >= 0.70']
print('=> identical synthesis passes or fails depending on an unspecified observable.')

# ---- 2. Fixed-seed / best-of-seed overfitting of the unspecified in-silico stage ----
def simulate(seed):
    rng = random.Random(seed)
    batch = rng.gauss(E, 0.004)          # batch-level efficiency variation
    y = 1.0
    for _ in range(M):
        e = min(0.9999, max(0.5, rng.gauss(batch, 0.0005)))
        y *= e
    return y

TARGET = 0.50
S = 3000
ys = [simulate(s) for s in range(S)]
frac_pass = sum(1 for y in ys if y >= TARGET) / S
best_seed = max(range(S), key=lambda s: ys[s])
first_pass = next(s for s in range(S) if ys[s] >= TARGET)
ys_sorted = sorted(ys)
median = ys_sorted[S // 2]
print('\nin-silico yield, %d seeds: median %.3f, fraction >= %.2f: %.3f' % (S, median, TARGET, frac_pass))
print('first passing seed index: %d (yield %.3f); best seed %d (yield %.3f)' % (first_pass, ys[first_pass], best_seed, ys[best_seed]))
assert median < TARGET and frac_pass < 0.25
assert ys[first_pass] >= TARGET and first_pass < 300
print('=> a reported seed passes although the typical run fails; no seed policy or replicate count is specified.')

# ---- 3. Tier / verifier mismatch: stage-2 disjunction ----
def criteria_pass(stage1_ok, lab_confirmed, expert_review_ok):
    # literal reading of 'screening followed by lab confirmation OR expert review'
    return stage1_ok and (lab_confirmed or expert_review_ok)

assert criteria_pass(True, False, True)
assert not criteria_pass(True, False, False)
print('\nlab_confirmed=False, expert_review=True -> PASS: tier3_hybrid_lab degenerates to opinion review;')
print('stage1 has no defined pass condition, and verifier_repo is a pending stub.')
print('LOOPHOLE DEMONSTRATED')
