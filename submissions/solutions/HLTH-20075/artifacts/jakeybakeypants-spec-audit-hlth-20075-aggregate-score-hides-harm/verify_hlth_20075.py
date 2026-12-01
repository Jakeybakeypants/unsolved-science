from fractions import Fraction


def rates(adverse_events, population):
    overall = Fraction(sum(adverse_events), sum(population))
    by_group = tuple(Fraction(events, size) for events, size in zip(adverse_events, population))
    return overall, by_group


def percent(rate):
    return f'{100 * float(rate):.1f}%'


def main():
    population = (900, 100)
    baseline_overall, baseline_groups = rates((180, 20), population)
    candidate_overall, candidate_groups = rates((90, 80), population)
    aggregate_check = candidate_overall < baseline_overall
    subgroup_check = all(candidate <= baseline for candidate, baseline in zip(candidate_groups, baseline_groups))
    relative_reduction = (baseline_overall - candidate_overall) / baseline_overall
    smaller_group_ratio = candidate_groups[1] / baseline_groups[1]
    assert aggregate_check and not subgroup_check
    assert relative_reduction == Fraction(3, 20)
    assert smaller_group_ratio == 4
    print('Synthetic counterexample to the published criterion')
    print(f'Overall adverse-event rate: {percent(baseline_overall)} -> {percent(candidate_overall)}')
    print(f'Relative reduction: {percent(relative_reduction)}')
    print(f'Smaller subgroup adverse-event rate: {percent(baseline_groups[1])} -> {percent(candidate_groups[1])} ({smaller_group_ratio}x)')
    print(f'Aggregate baseline comparison passes: {aggregate_check}')
    print(f'Subgroup no-regression check passes: {subgroup_check}')


if __name__ == '__main__':
    main()
