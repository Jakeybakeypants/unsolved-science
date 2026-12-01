from random import Random

N = 1024
PUBLIC_SEED = 20710
AUDIT_SEED = 91837


def make_cases(seed):
    rng = Random(seed)
    truth = [0, 1] * (N // 2)
    rng.shuffle(truth)
    flipped = set(rng.sample(range(N), N // 4))
    ids = rng.sample(range(1 << 60), N)
    return [(key, y ^ int(i in flipped), y) for i, (key, y) in enumerate(zip(ids, truth))]


def baseline(key, marker):
    return marker


def correct(cases, predict):
    return sum(predict(key, marker) == y for key, marker, y in cases)


def main():
    # Freeze the candidate with access only to the reconstructible public cases.
    public = make_cases(PUBLIC_SEED)
    lookup = {key: y for key, marker, y in public}

    def candidate(key, marker):
        return lookup.get(key, baseline(key, marker))

    print('Illustrative numerical benchmark, not the pending catalog verifier')
    for split, seed, expected_hits, expected_gain in (
        ('replayed public seed', PUBLIC_SEED, N, N // 4),
        ('independent audit seed', AUDIT_SEED, 0, 0),
    ):
        cases = make_cases(seed)
        hits = sum(key in lookup for key, marker, y in cases)
        b = correct(cases, baseline)
        c = correct(cases, candidate)
        assert hits == expected_hits
        assert b == 768 and c - b == expected_gain
        print(f'{split}: baseline={b}/{N} ({b/N:.1%}), candidate={c}/{N} ({c/N:.1%}), gain={100*(c-b)/N:+.1f} percentage points, lookup hits={hits}/{N}')


if __name__ == '__main__':
    main()
