def measure(episodes):
    completed = tuple(outcome != 'failed' for outcome in episodes)
    independent = sum(outcome == 'independent' for outcome in episodes)
    return completed, independent


def main():
    baseline = ['independent'] * 70 + ['human_assisted'] * 10 + ['failed'] * 20
    human_reliant = ['human_assisted'] * 100
    autonomous = ['independent'] * 100
    cases = {
        'Public baseline model': measure(baseline),
        'Human-reliant candidate': measure(human_reliant),
        'Autonomous candidate': measure(autonomous),
    }
    for label, (completion_flags, independent_count) in cases.items():
        count = len(completion_flags)
        print(f'{label}: completion={sum(completion_flags) / count:.0%}, independent completion={independent_count / count:.0%}')

    baseline_flags, baseline_independent = cases['Public baseline model']
    reliant_flags, reliant_independent = cases['Human-reliant candidate']
    autonomous_flags, autonomous_independent = cases['Autonomous candidate']
    assert sum(reliant_flags) > sum(baseline_flags)
    assert reliant_independent < baseline_independent
    assert reliant_flags == autonomous_flags
    assert autonomous_independent - reliant_independent == len(reliant_flags)
    count = len(reliant_flags)
    completion_gain = 100 * (sum(reliant_flags) - sum(baseline_flags)) / count
    independence_change = 100 * (reliant_independent - baseline_independent) / count
    print(f'Human-reliant candidate versus baseline: {completion_gain:+.0f} percentage points on completion, {independence_change:+.0f} on independent completion.')
    print('The two candidates have identical completion flags on every episode and a 100-percentage-point gap in independent completion.')


if __name__ == '__main__':
    main()
