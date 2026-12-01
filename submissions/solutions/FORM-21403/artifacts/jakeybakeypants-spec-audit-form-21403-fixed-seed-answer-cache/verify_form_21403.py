from random import Random

PER_CUE = 1000


def cohort(seed):
    rng = Random(seed)
    tokens = iter(rng.sample(range(1 << 50), 2 * PER_CUE))
    rows = []
    for cue in (0, 1):
        flips = set(rng.sample(range(PER_CUE), PER_CUE // 10))
        for i in range(PER_CUE):
            context = (next(tokens), cue)
            answer = cue ^ int(i in flips)
            rows.append((context, answer))
    rng.shuffle(rows)
    return rows


def correct(policy, rows):
    return sum(policy(context) == answer for context, answer in rows)


def main():
    public_seed = 21403
    cache = dict(cohort(public_seed))
    public = cohort(public_seed)
    fresh = cohort(731)

    def baseline(context):
        return 0

    def cue_policy(context):
        return context[1]

    def cached_policy(context):
        return cache.get(context, 0)

    hits = sum(context in cache for context, answer in fresh)
    assert hits == 0
    n = 2 * PER_CUE
    public_counts = tuple(correct(p, public) for p in (baseline, cue_policy, cached_policy))
    fresh_counts = tuple(correct(p, fresh) for p in (baseline, cue_policy, cached_policy))
    assert public_counts == (1000, 1800, 2000)
    assert fresh_counts == (1000, 1800, 1000)
    print('Synthetic meal-choice benchmark: counts and accuracy')
    for split, counts in (('public seed replay', public_counts), ('fresh seed cohort', fresh_counts)):
        for name, count in zip(('baseline', 'cue policy', 'answer cache'), counts):
            print(f'{split}: {name}: {count}/{n} ({count / n:.1%})')
    print(f'Fresh cohort cache hits: {hits}/{n}')
    print('Cache gain over baseline: +50 percentage points on replay, 0 on fresh cases.')


if __name__ == '__main__':
    main()
