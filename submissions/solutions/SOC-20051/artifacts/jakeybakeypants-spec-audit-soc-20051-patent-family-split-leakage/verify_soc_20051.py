from dataclasses import dataclass


FUNCTIONS = (
    'dampen vibration',
    'regulate pressure',
    'filter particles',
    'transfer heat',
    'store energy',
    'measure flow',
    'seal joints',
    'reduce friction',
)
FAMILIES_PER_FUNCTION = 20


@dataclass(frozen=True)
class Patent:
    family: str
    publication: str
    function: str
    description: str


def make_patents(family_cohort, publication_series):
    return [
        Patent(
            family=f'{family_cohort}-{function_index}-{family_index}',
            publication=f'{publication_series}-{function_index}-{family_index}',
            function=function,
            description=f'{publication_series} abstract: device designed to {function}',
        )
        for function_index, function in enumerate(FUNCTIONS)
        for family_index in range(FAMILIES_PER_FUNCTION)
    ]


def precision_at_10(test, score):
    hits = 0
    total = 0
    for query in FUNCTIONS:
        ranked = sorted(test, key=lambda patent: (-score(query, patent), patent.publication))
        hits += sum(patent.function == query for patent in ranked[:10])
        total += 10
    return hits, total


def fit_family_lookup(train):
    functions_by_family = {patent.family: patent.function for patent in train}

    def score(query, patent):
        return int(functions_by_family.get(patent.family) == query)

    return score


def text_score(query, patent):
    return int(query in patent.description)


def main():
    test = make_patents('target', 'test')
    test_families = {patent.family for patent in test}
    test_publications = {patent.publication for patent in test}
    regimes = (
        ('Publication-disjoint split', make_patents('target', 'train'), 160, (80, 80)),
        ('Family-disjoint split', make_patents('independent', 'train'), 0, (10, 80)),
    )
    for label, train, expected_overlap, expected_lookup in regimes:
        assert len(train) == len(test) == 160
        assert test_publications.isdisjoint(patent.publication for patent in train)
        assert all(sum(patent.function == function for patent in train) == 20 for function in FUNCTIONS)
        overlap = len(test_families.intersection(patent.family for patent in train))
        lookup = precision_at_10(test, fit_family_lookup(train))
        control = precision_at_10(test, text_score)
        assert overlap == expected_overlap
        assert lookup == expected_lookup
        assert control == (80, 80)
        print(f'{label}: {overlap}/{len(test_families)} test families seen in training')
        for name, (hits, total) in (('Family lookup', lookup), ('Function-text control', control)):
            print(f'  {name} P@10: {hits}/{total} = {hits / total:.1%}')
    print('Family lookup loses 87.5 percentage points on the identical test set when family overlap is removed.')


if __name__ == '__main__':
    main()
