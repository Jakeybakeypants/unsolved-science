from itertools import product

# Synthetic precedent fixture, not a claim about the source paper.
# Each row gives the forum, year, authority rank, opinion ID, and
# whether the opinion recognizes proposition P or expressly reserves it.
OPINIONS = (
    ('A', 2019, 1, 'A19', 'open'),
    ('A', 2020, 2, 'A20', 'recognized'),
    ('B', 2019, 1, 'B19', 'open'),
)


def classify(forum, year):
    eligible = [row for row in OPINIONS if row[0] == forum and row[1] <= year]
    # In this fixture, rank 2 controls over rank 1 within its own forum.
    # The corpus is complete and each queried scope has eligible authority.
    controlling = max(eligible, key=lambda row: (row[2], row[1]))
    return controlling[4], controlling[3]


def main():
    results = {}
    for forum, year in product(('A', 'B'), (2019, 2020)):
        result = classify(forum, year)
        results[forum, year] = result[0]
        print(f'Forum {forum}, year-end {year}: {result[0]} (authority {result[1]})')
    forum_flip = int(results['A', 2020] != results['B', 2020])
    date_flip = int(results['A', 2019] != results['A', 2020])
    labels = set(results.values())
    assert results == {('A', 2019): 'open', ('A', 2020): 'recognized', ('B', 2019): 'open', ('B', 2020): 'open'}
    assert forum_flip == date_flip == 1
    assert labels == {'open', 'recognized'}
    print(f'Distinct answers from one corpus and one rule: {len(labels)}')
    print(f'Opposite answers by changing only forum: {forum_flip}')
    print(f'Opposite answers by changing only cutoff: {date_flip}')
    print('Both labels can be selected by scope choice; no verifier acceptance is simulated.')


if __name__ == '__main__':
    main()
