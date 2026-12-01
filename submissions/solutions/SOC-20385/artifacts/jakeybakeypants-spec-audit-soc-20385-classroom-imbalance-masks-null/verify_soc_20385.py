from itertools import combinations
from math import erfc, sqrt


def main():
    # Eight classrooms have 100 students each. Each student's binary
    # archaeology assessment outcome is identical at baseline and under
    # either assignment at follow-up. The counts represent those students.
    students_per_class = 100
    baseline = (80, 80, 80, 80, 20, 20, 20, 20)
    followup_with_tool = baseline
    followup_without_tool = baseline
    classrooms = range(len(baseline))
    assigned_tool = frozenset((0, 1, 2, 4))
    followup = tuple(
        followup_with_tool[i] if i in assigned_tool else followup_without_tool[i]
        for i in classrooms
    )
    students_per_arm = len(assigned_tool) * students_per_class

    def arm_difference_count(outcomes, tool_classes):
        tool_total = sum(outcomes[i] for i in tool_classes)
        return 2 * tool_total - sum(outcomes)

    observed = arm_difference_count(followup, assigned_tool)
    pooled_rate = sum(followup) / (2 * students_per_arm)
    naive_se = sqrt(pooled_rate * (1 - pooled_rate) * 2 / students_per_arm)
    naive_z = (observed / students_per_arm) / naive_se
    naive_p = erfc(abs(naive_z) / sqrt(2))
    assignments = list(combinations(classrooms, len(assigned_tool)))
    extreme = sum(
        abs(arm_difference_count(followup, assignment)) >= abs(observed)
        for assignment in assignments
    )
    classroom_p = extreme / len(assignments)
    changes = tuple(post - pre for pre, post in zip(baseline, followup))
    change_effect = arm_difference_count(changes, assigned_tool) / students_per_arm
    true_effect = sum(
        with_tool - without_tool
        for with_tool, without_tool in zip(followup_with_tool, followup_without_tool)
    ) / (len(baseline) * students_per_class)

    assert observed == 120 and naive_p < 1e-16
    assert (extreme, len(assignments)) == (34, 70)
    assert change_effect == true_effect == 0
    print(f'Post-test gap: {observed / students_per_arm:+.1%}')
    print(f'Naive student-level two-sided p-value: {naive_p:.3g}')
    print(f'Exact classroom randomization p-value: {extreme}/{len(assignments)} = {classroom_p:.6f}')
    print(f'Between-arm difference in learning gains: {change_effect:.1%}')
    print(f'True causal effect: {true_effect:.1%}')


if __name__ == '__main__':
    main()
