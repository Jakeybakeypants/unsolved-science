def full_refresh_totals(commits):
    return [sum(amount for _, amount in commits[:count])
            for count in range(1, len(commits) + 1)]


def event_watermark_totals(commits):
    watermark = -1
    total = 0
    totals = []
    for event_time, amount in commits:
        if event_time > watermark:
            total += amount
            watermark = event_time
        totals.append(total)
    return totals


def main():
    ordinary_facts = [(event_time, 1) for event_time in range(1, 101)]
    earlier_fact = (0, 9900)
    ordered_commits = [earlier_fact] + ordinary_facts
    late_commits = ordinary_facts + [earlier_fact]
    assert sorted(ordered_commits) == sorted(late_commits)

    ordered_expected = full_refresh_totals(ordered_commits)
    ordered_actual = event_watermark_totals(ordered_commits)
    late_expected = full_refresh_totals(late_commits)
    late_actual = event_watermark_totals(late_commits)
    assert ordered_actual == ordered_expected
    assert late_actual[:-1] == late_expected[:-1]
    assert late_expected[-1] == ordered_expected[-1] == 10000
    assert late_actual[-1] == 100

    matching = sum(actual == expected for actual, expected in zip(ordered_actual, ordered_expected))
    undercount = (late_expected[-1] - late_actual[-1]) / late_expected[-1]
    print(f'Event-time-ordered exact screen: {matching}/{len(ordered_expected)} checkpoints match')
    print(f'Same facts with a late commit: expected {late_expected[-1]}, observed {late_actual[-1]}')
    print(f'Final total undercount: {undercount:.0%}')


if __name__ == '__main__':
    main()
