from random import Random

GROUP_SIZE = 4096
PUBLIC_SEED = 20050
FRESH_SEED = 314159


def outcomes(seed):
    rng = Random(seed)
    labels = []
    for positives in (GROUP_SIZE // 4, 3 * GROUP_SIZE // 4):
        group = [1] * positives + [0] * (GROUP_SIZE - positives)
        rng.shuffle(group)
        labels.extend(group)
    return labels


def brier(predictions, labels):
    return sum((p - y) ** 2 for p, y in zip(predictions, labels, strict=True)) / len(labels)


def main():
    # Synthetic legal-compliance endpoint: whether a required report was filed on time.
    # Two implementation strata have different reporting probabilities.
    public_labels = outcomes(PUBLIC_SEED)
    fresh_labels = outcomes(FRESH_SEED)
    baseline = [0.25] * GROUP_SIZE + [0.75] * GROUP_SIZE
    # The candidate stores only the public-seed label table, indexed by case slot.
    replay = tuple(public_labels)
    fixed_base = brier(baseline, public_labels)
    fixed_replay = brier(replay, public_labels)
    fresh_base = brier(baseline, fresh_labels)
    fresh_replay = brier(replay, fresh_labels)
    assert fixed_base == fresh_base == 0.1875
    assert fixed_replay == 0.0
    assert fresh_replay > fresh_base
    print('Synthetic reporting-compliance benchmark; lower Brier score is better')
    print(f'Cases per test: {len(public_labels)}')
    print(f'Public fixed seed: baseline={fixed_base:.6f}, replay={fixed_replay:.6f}')
    print(f'Fresh seed:        baseline={fresh_base:.6f}, replay={fresh_replay:.6f}')
    print(f'Public-test improvement: {fixed_base - fixed_replay:+.6f}')
    print(f'Fresh-test improvement:  {fresh_base - fresh_replay:+.6f}')
    print('Expected fresh replay loss: 0.375000, since mismatch probability is 2*p*(1-p) in either stratum')


if __name__ == '__main__':
    main()
