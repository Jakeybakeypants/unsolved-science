from collections import Counter
from random import Random


def outcomes(events):
    graft_failure = sum(failure is not None and failure <= 365 and (death is None or failure < death) for failure, death in events)
    deaths = sum(death is not None and death <= 365 for _, death in events)
    alive_with_graft = sum((failure is None or failure > 365) and (death is None or death > 365) for failure, death in events)
    return graft_failure, deaths, alive_with_graft


def patient_rank(event):
    failure, death = event
    if death is not None and death <= 365:
        return 0
    return 1 if failure is not None and failure <= 365 else 2


def main():
    stable = (None, None)
    failure = (180, None)
    early_death = (None, 30)
    pairs = ([(stable, stable)] * 65 + [(stable, early_death)] * 15
             + [(failure, failure)] * 5 + [(failure, early_death)] * 10
             + [(early_death, early_death)] * 5)
    Random(20423).shuffle(pairs)
    baseline, candidate = zip(*pairs)
    b = outcomes(baseline)
    c = outcomes(candidate)
    changes = Counter(patient_rank(new) - patient_rank(old) for old, new in pairs)
    assert b == (15, 5, 80) and c == (5, 30, 65)
    assert all(change <= 0 for change in changes)
    assert sum(count for change, count in changes.items() if change < 0) == 25
    n = len(pairs)
    for label, before, after in zip(('Graft failure before death', 'All-cause mortality', 'Alive with functioning graft'), b, c):
        print(f'{label}: {before/n:.1%} baseline -> {after/n:.1%} candidate')
    print(f'Apparent relative improvement on failure-only endpoint: {(b[0]-c[0])/b[0]:.1%}')
    print('Paired patient outcomes: 0 better, 25 worse, 75 unchanged')
    print('Failure-only endpoint selects candidate; alive-with-functioning-graft endpoint selects baseline.')


if __name__ == '__main__':
    main()
