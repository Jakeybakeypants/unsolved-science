from math import sqrt

# Quasi-static knee-extension trials at a fixed joint angle.
# Torques are in N m. Capacity is the maximum voluntary extension torque.
TARGETS = (38, 42, 46, 50)


def trial(capacity, assist):
    rows = []
    for target in TARGETS:
        requested_human = max(0, target - assist)
        human = min(capacity, requested_human)
        rows.append((target, assist, human, assist + human))
    return tuple(rows)


def rmse(rows):
    return sqrt(sum((target - measured) ** 2 for target, _, _, measured in rows) / len(rows))


def screened_evidence(post_capacity):
    return trial(25, 0), trial(25, 10), trial(post_capacity, 30)


def main():
    recovery = screened_evidence(55)
    deterioration = screened_evidence(21)
    assert recovery == deterioration
    baseline_off, baseline_on, followup_on = map(rmse, recovery)
    recovery_off = rmse(trial(55, 0))
    deterioration_off = rmse(trial(21, 0))
    assert followup_on == 0 < baseline_on
    assert recovery_off < baseline_off < deterioration_off
    print('Both cases have identical baseline and assisted follow-up records, including human and device torque.')
    print('Follow-up rows (target, device, human, total):', recovery[-1])
    print(f'Assisted RMSE, baseline to follow-up in both cases: {baseline_on:.3f} to {followup_on:.3f} N m')
    print(f'Unassisted baseline RMSE in both cases: {baseline_off:.3f} N m')
    print(f'Unassisted follow-up RMSE with recovery: {recovery_off:.3f} N m (change {recovery_off - baseline_off:+.3f})')
    print(f'Unassisted follow-up RMSE with deterioration: {deterioration_off:.3f} N m (change {deterioration_off - baseline_off:+.3f})')
    print('Result: exact agreement on the submitted measurements cannot determine even the direction of unassisted change.')


if __name__ == '__main__':
    main()
