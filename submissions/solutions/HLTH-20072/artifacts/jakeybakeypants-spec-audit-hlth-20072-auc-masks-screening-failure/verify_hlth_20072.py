from bisect import bisect_left, bisect_right


def auc(positives, negatives):
    ordered = sorted(negatives)
    twice_wins = sum(bisect_left(ordered, s) + bisect_right(ordered, s) for s in positives)
    return twice_wins / (2 * len(positives) * len(negatives))


def best_at_fp_budget(positives, negatives, budget):
    # With distinct negative scores, this is the most permissive feasible cutoff.
    cutoff = sorted(negatives, reverse=True)[budget]
    return sum(s > cutoff for s in positives), sum(s > cutoff for s in negatives)


baseline_pos = list(range(20000, 20085)) + list(range(-15, 0))
baseline_neg = list(range(10000))
candidate_pos = list(range(12000, 12100))
candidate_neg = list(range(9500)) + list(range(13000, 13500))
budget = 100

base_auc = auc(baseline_pos, baseline_neg)
cand_auc = auc(candidate_pos, candidate_neg)
base_tp, base_fp = best_at_fp_budget(baseline_pos, baseline_neg, budget)
cand_tp, cand_fp = best_at_fp_budget(candidate_pos, candidate_neg, budget)
assert (base_auc, cand_auc) == (0.85, 0.95)
assert (base_tp, base_fp, cand_tp, cand_fp) == (85, 100, 0, 100)

# Even mixing thresholds cannot rescue sensitivity at this expected FP budget.
min_fp_for_any_tp = sum(s > max(candidate_pos) for s in candidate_neg)
assert min_fp_for_any_tp == 500
mixed_sensitivity_bound = budget / min_fp_for_any_tp
print(f'AUROC: baseline={base_auc:.2f}, candidate={cand_auc:.2f}, gain={cand_auc - base_auc:+.2f}')
print(f'Best deterministic thresholds at 99% specificity or higher: baseline detects {base_tp}/100 cases; candidate detects {cand_tp}/100')
print(f'False positives at those thresholds: baseline={base_fp}/10000, candidate={cand_fp}/10000')
print(f'Candidate sensitivity under randomized thresholds at the same expected FP budget: at most {mixed_sensitivity_bound:.0%}')
