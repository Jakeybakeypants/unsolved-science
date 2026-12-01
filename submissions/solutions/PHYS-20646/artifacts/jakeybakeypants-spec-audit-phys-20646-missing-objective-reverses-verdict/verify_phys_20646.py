from collections import Counter


def score(schedule, durations):
    assigned = Counter(job for machine in schedule for job in machine)
    assert assigned == Counter(durations.keys())
    completion_times = []
    for machine in schedule:
        clock = 0
        for job in machine:
            clock += durations[job]
            completion_times.append(clock)
    return max(completion_times), sum(completion_times)


def main():
    # All jobs are released at time zero. Each machine runs its list in order.
    durations = {0: 100, **dict.fromkeys(range(1, 101), 1)}
    baseline = ([0], list(range(1, 101)))
    candidate = (list(range(1, 51)) + [0], list(range(51, 101)))
    baseline_scores = score(baseline, durations)
    candidate_scores = score(candidate, durations)
    assert baseline_scores == (100, 5150)
    assert candidate_scores == (150, 2700)
    assert baseline_scores[0] == max(durations.values())
    for metric, reference, submitted in zip(
        ('Makespan', 'Total flow time'), baseline_scores, candidate_scores
    ):
        change = 100 * (submitted - reference) / reference
        verdict = 'PASS' if submitted < reference else 'FAIL'
        print(f'{metric}: baseline={reference}, candidate={submitted}, change={change:+.2f}%, verdict={verdict}')
    assert candidate_scores[0] > baseline_scores[0]
    assert candidate_scores[1] < baseline_scores[1]


if __name__ == '__main__':
    main()
