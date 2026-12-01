from collections import Counter, defaultdict
from random import Random


def make_data():
    rng = Random(21361)
    by_site = {}
    for pair in range(10):
        labels = [0, 1]
        rng.shuffle(labels)
        for offset, taxon in enumerate(labels):
            site = 2 * pair + offset
            morph = [taxon] * 30 + [1 - taxon] * 10
            rng.shuffle(morph)
            by_site[site] = [(site, call, taxon) for call in morph]
    return by_site


def score(train, test):
    counts = defaultdict(Counter)
    overall = Counter()
    for site, _, taxon in train:
        counts[site][taxon] += 1
        overall[taxon] += 1
    fallback = int(overall[1] > overall[0])
    lookup = {site: int(c[1] > c[0]) for site, c in counts.items()}
    site_correct = sum(lookup.get(site, fallback) == taxon for site, _, taxon in test)
    morph_correct = sum(call == taxon for _, call, taxon in test)
    return site_correct / len(test), morph_correct / len(test)


def main():
    by_site = make_data()
    rng = Random(17)
    train, test = [], []
    for rows in by_site.values():
        held = set(rng.sample(range(len(rows)), 10))
        for i, row in enumerate(rows):
            (test if i in held else train).append(row)
    same_sites = score(train, test)
    grouped_train = [row for site in range(16) for row in by_site[site]]
    grouped_test = [row for site in range(16, 20) for row in by_site[site]]
    new_sites = score(grouped_train, grouped_test)
    assert same_sites[0] == 1.0 and same_sites[0] > same_sites[1]
    assert new_sites == (0.5, 0.75)
    print('Synthetic acceptance-rule counterexample; not a run of the pending adapter.')
    print(f'Fixed-seed specimen split ({len(test)} test shells, all sites seen): site-only {same_sites[0]:.1%}, morphology {same_sites[1]:.1%}.')
    print(f'Site-disjoint split ({len(grouped_test)} test shells, no sites seen): site-only {new_sites[0]:.1%}, morphology {new_sites[1]:.1%}.')
    print('The same site-only method goes from beating the baseline to trailing it by 25 percentage points.')


if __name__ == '__main__':
    main()
