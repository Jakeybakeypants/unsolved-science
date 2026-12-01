from itertools import combinations, product


def reference(a, b):
    return min((a, b), key=lambda route: (-route[0], route[1]))


def reversed_priority(a, b):
    return min((a, b), key=lambda route: (route[1], -route[0]))


def main():
    # Each route has (local preference, AS path length). All are eligible.
    routes = list(product((100, 200, 300), (1, 2, 3)))
    pairs = list(combinations(routes, 2))
    fixtures = [
        (a, b) for a, b in pairs
        if (a[0] - b[0]) * (a[1] - b[1]) <= 0
    ]
    assert {route for pair in fixtures for route in pair} == set(routes)
    fixture_errors = sum(reference(a, b) != reversed_priority(a, b) for a, b in fixtures)
    failures = [(a, b) for a, b in pairs if reference(a, b) != reversed_priority(a, b)]
    assert (len(fixtures), len(pairs), fixture_errors, len(failures)) == (27, 36, 0, 9)
    print(f'Exact fixture check: {fixture_errors} errors on {len(fixtures)} comparisons covering all {len(routes)} route profiles')
    print(f'Exhaustive check on the same profiles: {len(failures)}/{len(pairs)} wrong winners (25%); every conflict is wrong')
    a, b = failures[0]
    print(f'Counterexample: {a} versus {b}; preference-first winner {reference(a, b)}, length-first winner {reversed_priority(a, b)}')


if __name__ == '__main__':
    main()
