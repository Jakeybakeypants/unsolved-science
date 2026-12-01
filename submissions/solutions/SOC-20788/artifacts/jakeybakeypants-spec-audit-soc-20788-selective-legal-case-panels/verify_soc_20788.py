from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    case_id: int
    issue: int
    china: int
    germany: int
    eu: int


def agreement_counts(cases):
    return (
        sum(case.china == case.germany for case in cases),
        sum(case.china == case.eu for case in cases),
    )


def composition(cases):
    return Counter((case.issue, case.china) for case in cases)


def report(label, cases):
    german, european = agreement_counts(cases)
    n = len(cases)
    print(f'{label}: n={n}, China-Germany={german}/{n} ({german/n:.0%}), '
          f'China-EU={european}/{n} ({european/n:.0%})')


def main():
    # Synthetic binary outcomes for harmonized fact patterns in five issue strata.
    universe = []
    for issue in range(1, 6):
        for china in (0, 1):
            for position in range(10):
                germany = china if position < 2 else 1 - china
                eu = 1 - germany
                universe.append(Case(len(universe), issue, china, germany, eu))

    # Take two cases per stratum and Chinese outcome for each chosen comparator.
    germany_panel = []
    eu_panel = []
    for issue in range(1, 6):
        for china in (0, 1):
            cell = [case for case in universe if case.issue == issue and case.china == china]
            germany_panel.extend([case for case in cell if case.germany == case.china][:2])
            eu_panel.extend([case for case in cell if case.eu == case.china][:2])

    source_rows = {case.case_id: case for case in universe}
    assert all(source_rows[case.case_id] == case for case in germany_panel + eu_panel)
    assert len({case.case_id for case in germany_panel + eu_panel}) == 40
    assert composition(germany_panel) == composition(eu_panel)
    assert all(count == 2 for count in composition(germany_panel).values())
    assert agreement_counts(universe) == (20, 80)
    assert agreement_counts(germany_panel) == (20, 0)
    assert agreement_counts(eu_panel) == (0, 20)

    report('Full synthetic case frame', universe)
    report('Germany-selected panel', germany_panel)
    report('EU-selected panel', eu_panel)
    print('Both panels reproduce exactly from source rows and have identical issue and Chinese-outcome composition.')
    print('Selecting the Germany panel changes the Germany-minus-EU agreement gap from -60 to +100 percentage points.')


if __name__ == '__main__':
    main()
