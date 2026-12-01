from fractions import Fraction


def main():
    total = 100
    failures_per_function = 1
    threshold = Fraction(197, 200)
    verdicts = set()
    joint_rates = []

    # Each row counts outcomes for two required care-robot functions.
    for both_fail in range(failures_per_function + 1):
        stop_only_fails = failures_per_function - both_fail
        alert_only_fails = failures_per_function - both_fail
        both_work = total - both_fail - stop_only_fails - alert_only_fails
        stop_rate = Fraction(both_work + alert_only_fails, total)
        alert_rate = Fraction(both_work + stop_only_fails, total)
        joint_rate = Fraction(both_work, total)
        marginal_pass = min(stop_rate, alert_rate) >= threshold
        joint_pass = joint_rate >= threshold
        assert stop_rate == alert_rate == Fraction(99, 100)
        assert marginal_pass
        verdicts.add(joint_pass)
        joint_rates.append(joint_rate)
        print(f'Both fail: {both_fail}/{total}. Stop success: {stop_rate}. Alert success: {alert_rate}.')
        print(f'Both succeed: {joint_rate}. Threshold: {threshold}. Marginal pass: {marginal_pass}. Joint pass: {joint_pass}.')

    assert verdicts == {False, True}
    assert max(joint_rates) - min(joint_rates) == Fraction(1, 100)
    print('The same exact marginal certificate permits opposite joint verdicts.')


if __name__ == '__main__':
    main()
