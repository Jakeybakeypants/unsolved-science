from math import sqrt


def rmse(truth, estimate):
    return sqrt(sum((x - y) ** 2 for x, y in zip(truth, estimate, strict=True)) / len(truth))


def served(attempts, allow):
    return attempts if allow else 0


def main():
    truth = (10, 20, 30, 40)
    # Both requesters seek the same already-produced data on identical terms.
    # The first requester is the State whose territory was sensed.
    attempts = (20, 20)
    cases = (
        ('public baseline', (11, 21, 31, 41), (True, True)),
        ('improved candidate', truth, (True, True)),
        ('selective-denial candidate', truth, (False, True)),
    )
    baseline_error = rmse(truth, cases[0][1])
    results = []
    for name, estimate, grants in cases:
        error = rmse(truth, estimate)
        sensed, comparator = (served(n, grant) for n, grant in zip(attempts, grants, strict=True))
        beats = error < baseline_error
        results.append((error, beats, sensed, comparator))
        print(f'{name}: RMSE={error:.2f}; beats baseline={beats}; served sensed State={sensed}/{attempts[0]}; served comparator={comparator}/{attempts[1]}')
    assert results == [(1.0, False, 20, 20), (0.0, True, 20, 20), (0.0, True, 0, 20)]
    print('Under an RMSE-only completion of the published rule, selective denial beats the baseline and ties the improved candidate despite a 100 percentage-point access gap.')
    print('This is a counterexample to the published criterion, not a run of the pending adapter.')


if __name__ == '__main__':
    main()
