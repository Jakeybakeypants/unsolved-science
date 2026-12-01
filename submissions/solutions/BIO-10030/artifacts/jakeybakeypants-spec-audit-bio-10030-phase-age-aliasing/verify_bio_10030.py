from collections import defaultdict
from math import sqrt
from statistics import mean


def main():
    period = 24
    ages = list(range(2 * period))
    phase_by_age = {age: age % period for age in ages}
    decoder = {phase_by_age[age]: age for age in ages[:period]}
    first_rmse = sqrt(mean((decoder[phase_by_age[a]] - a) ** 2 for a in ages[:period]))
    second_rmse = sqrt(mean((decoder[phase_by_age[a]] - a) ** 2 for a in ages[period:]))
    groups = defaultdict(list)
    for age, phase in phase_by_age.items():
        groups[phase].append(age)
    # For each readout, the conditional mean minimizes squared error.
    min_rmse = sqrt(sum(sum((a - mean(group)) ** 2 for a in group)
                        for group in groups.values()) / len(ages))
    assert len(groups) == 24 and all(len(group) == 2 and group[1] - group[0] == 24 for group in groups.values())
    assert (first_rmse, second_rmse, min_rmse) == (0, 24, 12)
    print(f'First-cycle calibration RMSE: {first_rmse:.1f} h')
    print(f'Second-cycle test RMSE: {second_rmse:.1f} h')
    print(f'Identical-readout age pairs separated by 24 h: {len(groups)}')
    print(f'Best possible phase-only age RMSE over both cycles: {min_rmse:.1f} h')


if __name__ == '__main__':
    main()
