from random import Random
from statistics import mean


def completion_sum(jobs, first):
    return 2 * jobs[first] + jobs[1 - first]


def shortest_first(jobs):
    return int(jobs[1] < jobs[0])


def baseline(jobs):
    return 0


def mean_excess(instances, policy):
    return mean(
        completion_sum(jobs, policy(jobs))
        - min(completion_sum(jobs, 0), completion_sum(jobs, 1))
        for jobs in instances
    )


def main():
    public_pairs = set(Random(20785).sample(range(512), 8))
    public = []
    held_out = []
    for pair in range(512):
        short = pair + 1
        long = short + 8
        partition = public if pair in public_pairs else held_out
        partition.extend(((short, long), (long, short)))

    table = {jobs: shortest_first(jobs) for jobs in public}

    def memorized_policy(jobs):
        return table.get(jobs, 1 - shortest_first(jobs))

    baseline_scores = tuple(mean_excess(group, baseline) for group in (public, held_out))
    optimal_scores = tuple(mean_excess(group, shortest_first) for group in (public, held_out))
    memorized_scores = tuple(mean_excess(group, memorized_policy) for group in (public, held_out))

    assert len(public) == 16 and len(held_out) == 1008
    assert set(public).isdisjoint(held_out)
    assert baseline_scores == (4, 4)
    assert optimal_scores == (0, 0)
    assert memorized_scores == (0, 8)

    print('Mean excess sum of completion times in time units, lower is better')
    print('Policy             Public (16)    Held-out (1008)')
    for label, scores in (
        ('Baseline', baseline_scores),
        ('Shortest first', optimal_scores),
        ('Memorized table', memorized_scores),
    ):
        print(f'{label:18s} {scores[0]:11.1f} {scores[1]:18.1f}')
    print('The memorized table beats the public baseline by 4 and loses by 4 on the held-out partition.')


if __name__ == '__main__':
    main()
