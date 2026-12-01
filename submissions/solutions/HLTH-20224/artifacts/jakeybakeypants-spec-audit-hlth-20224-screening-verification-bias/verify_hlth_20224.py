from math import isclose

# Synthetic paired screening cohort. A reproduces the historical referral rule.
# Columns: A result, B result, stratum size, confirmed cases, workup performed.
OBSERVED = ((1, 1, 100, 80, True), (1, 0, 100, 20, True),
            (0, 1, 100, None, False), (0, 0, 9700, None, False))


def scores(rule, cases):
    total = sum(row[2] for row in OBSERVED)
    tp = sum(k for row, k in zip(OBSERVED, cases) if row[rule])
    fp = sum(row[2] - k for row, k in zip(OBSERVED, cases) if row[rule])
    positives = sum(cases)
    negatives = total - positives
    return tp / positives, 1 - fp / negatives, (tp + negatives - fp) / total


def report(label, cases):
    candidate, baseline = scores(0, cases), scores(1, cases)
    print(label)
    for name, values in [('Candidate A', candidate), ('Baseline B', baseline)]:
        print(f'  {name}: sensitivity={values[0]:.4%}, specificity={values[1]:.4%}, accuracy={values[2]:.4%}')
    print(f'  Candidate minus baseline accuracy: {100 * (candidate[2] - baseline[2]):+.2f} percentage points')
    return candidate, baseline


if __name__ == '__main__':
    proxy = tuple(row[3] if row[4] else 0 for row in OBSERVED)
    world_1 = (80, 20, 0, 80)
    world_2 = (80, 20, 60, 20)
    for world in (world_1, world_2):
        assert all(0 <= k <= row[2] for row, k in zip(OBSERVED, world))
        observed_counts = tuple(k if row[4] else None for row, k in zip(OBSERVED, world))
        assert observed_counts == tuple(row[3] for row in OBSERVED)
    assert sum(world_1) == sum(world_2) == 180
    print('Both worlds have identical observed records and 180 true cases among 10000 people.')
    pairs = [report('Benchmark: unverified records coded negative', proxy),
             report('World 1: complete reference labels', world_1),
             report('World 2: complete reference labels', world_2)]
    for (candidate, baseline), expected in zip(pairs, (0.004, 0.004, -0.008)):
        assert isclose(candidate[2] - baseline[2], expected, abs_tol=1e-12)
    assert all(a > b for a, b in zip(*pairs[0]))
    assert all(a > b for a, b in zip(*pairs[1]))
    assert all(a < b for a, b in zip(*pairs[2]))
