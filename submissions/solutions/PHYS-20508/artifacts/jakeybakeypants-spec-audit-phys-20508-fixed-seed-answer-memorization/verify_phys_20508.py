from fractions import Fraction
from itertools import combinations
from random import Random


def accuracy(predictions, outcomes):
    return Fraction(sum(a == b for a, b in zip(predictions, outcomes)), len(outcomes))


def main():
    # Illustrative allocation benchmark with eight case IDs and four positive outcomes.
    case_count = 8
    case_ids = tuple(range(case_count))
    public_positive_ids = set(Random(20508).sample(case_ids, case_count // 2))
    public_outcomes = tuple(int(case_id in public_positive_ids) for case_id in case_ids)
    baseline = (0,) * case_count
    memorized = public_outcomes

    # The lookup submission emits its stored vector for every scenario.
    baseline_public = accuracy(baseline, public_outcomes)
    lookup_public = accuracy(memorized, public_outcomes)
    assert accuracy(memorized, public_outcomes) == lookup_public

    lookup_scores = []
    baseline_scores = []
    for positives in combinations(case_ids, case_count // 2):
        outcomes = tuple(int(case_id in positives) for case_id in case_ids)
        lookup_scores.append(accuracy(memorized, outcomes))
        baseline_scores.append(accuracy(baseline, outcomes))

    scenario_count = len(lookup_scores)
    lookup_mean = sum(lookup_scores) / scenario_count
    baseline_mean = sum(baseline_scores) / scenario_count
    lookup_worst = min(lookup_scores)
    assert scenario_count == 70
    assert lookup_public - baseline_public == Fraction(1, 2)
    assert lookup_mean == baseline_mean == Fraction(1, 2)
    assert lookup_worst == 0
    print(f'Public fixed seed: baseline={float(baseline_public):.0%}, lookup={float(lookup_public):.0%}, gain=50 percentage points')
    print(f'Exact mean across {scenario_count} equally weighted balanced scenarios: baseline={float(baseline_mean):.0%}, lookup={float(lookup_mean):.0%}')
    print(f'Worst-case lookup accuracy: {float(lookup_worst):.0%}')


if __name__ == '__main__':
    main()
