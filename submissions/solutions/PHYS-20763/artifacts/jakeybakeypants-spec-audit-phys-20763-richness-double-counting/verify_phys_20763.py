from itertools import combinations
from statistics import mean


def main():
    worlds = {
        'overlapping': (set(range(100)), set(range(100)), set(range(100, 199)), set(range(199, 297))),
        'disjoint': (set(range(100)), set(range(100, 200)), set(range(200, 299)), set(range(299, 397))),
    }
    pairs = list(combinations(range(4), 2))
    observed_scores = []
    for label, sites in worlds.items():
        # One-step threat model: protected sites retain all species;
        # every unprotected site loses all local populations.
        local_sum = {p: sum(len(sites[i]) for i in p) for p in pairs}
        regional = {p: len(sites[p[0]] | sites[p[1]]) for p in pairs}
        observed_scores.append(local_sum)
        chosen = max(pairs, key=local_sum.__getitem__)
        best = max(pairs, key=regional.__getitem__)
        baseline_local = mean(local_sum.values())
        baseline_regional = mean(regional.values())
        assert chosen == (0, 1)
        assert local_sum[chosen] == 200 > baseline_local == 198.5
        if label == 'overlapping':
            assert regional[chosen] == min(regional.values()) == 100
            assert regional[chosen] < baseline_regional < regional[best] == 199
        else:
            assert regional[chosen] == regional[best] == 200
        print(f'{label}: protect {chosen}; summed site richness {local_sum[chosen]} vs uniform baseline {baseline_local:.1f}')
        print(f'{label}: distinct species retained {regional[chosen]} vs uniform baseline {baseline_regional:.3f}; optimum {regional[best]} at {best}')
    assert observed_scores[0] == observed_scores[1]
    print('All six reported site-sum scores match across worlds, but the selected pair changes from worst to best for regional retention.')


if __name__ == '__main__':
    main()
