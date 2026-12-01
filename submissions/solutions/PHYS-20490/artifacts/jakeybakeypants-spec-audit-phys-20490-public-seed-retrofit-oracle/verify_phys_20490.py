from random import Random

# Two equally exposed districts, each with 100 buildings. The cumulative
# retrofit budget covers 100 buildings before a year-20 earthquake hits
# exactly one district. There is no advance signal of which district it hits.
N = 100
PUBLIC_SEED = 20490


def failures(retrofits_a, hit):
    assert 0 <= retrofits_a <= N
    protected = (retrofits_a, N - retrofits_a)
    return N - protected[hit]


def main():
    public_hit = Random(PUBLIC_SEED).randrange(2)
    baseline = N // 2
    tuned_plan = N if public_hit == 0 else 0
    public_baseline = failures(baseline, public_hit)
    public_tuned = failures(tuned_plan, public_hit)
    baseline_losses = tuple(failures(baseline, hit) for hit in range(2))
    tuned_losses = tuple(failures(tuned_plan, hit) for hit in range(2))
    all_plans = [tuple(failures(a, hit) for hit in range(2)) for a in range(N + 1)]
    best_mean = min(sum(pair) / 2 for pair in all_plans)
    best_worst = min(max(pair) for pair in all_plans)
    assert (public_baseline, public_tuned) == (50, 0)
    assert failures(tuned_plan, 1 - public_hit) == 100
    assert sum(baseline_losses) / 2 == sum(tuned_losses) / 2 == best_mean == 50
    assert best_worst == max(baseline_losses) == 50
    assert max(tuned_losses) == 100
    print(f'Public fixed-seed failures: baseline {public_baseline}, seed-tuned {public_tuned} (100% reduction)')
    print(f'Opposite earthquake branch: baseline {failures(baseline, 1 - public_hit)}, seed-tuned {failures(tuned_plan, 1 - public_hit)}')
    print(f'Equal-probability expected failures: baseline {sum(baseline_losses) / 2:g}, seed-tuned {sum(tuned_losses) / 2:g}')
    print(f'Worst-case failures: baseline {max(baseline_losses)}, seed-tuned {max(tuned_losses)}')
    print(f'Exhaustive check of {len(all_plans)} full-budget allocations: minimum expected failures {best_mean:g}, minimum worst-case failures {best_worst}')


if __name__ == '__main__':
    main()
