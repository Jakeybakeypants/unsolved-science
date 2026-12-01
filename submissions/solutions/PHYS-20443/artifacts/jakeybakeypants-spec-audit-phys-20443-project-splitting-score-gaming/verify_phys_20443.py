def simulate(groups, unit_cost):
    # Each outcome is a distinct local benefit delivered at time 1.
    events = tuple(sorted((outcome, 1, unit_cost) for group in groups for outcome in group))
    assert len({outcome for outcome, _, _ in events}) == len(events)
    assert sum(cost for _, _, cost in events) == 12
    assert all(groups)
    return {'groups': groups, 'events': events}


def project_score(run):
    # One win per reported project that delivers a local benefit.
    return sum(bool(group) for group in run['groups'])


def outcome_score(run):
    return len({outcome for outcome, _, _ in run['events']})


def main():
    baseline = simulate(((0, 1, 2), (3, 4, 5)), 2)
    relabeled = simulate(tuple((i,) for i in range(6)), 2)
    inferior = simulate(tuple((i,) for i in range(4)), 3)
    assert baseline['events'] == relabeled['events']
    assert project_score(relabeled) == 3 * project_score(baseline)
    assert outcome_score(relabeled) == outcome_score(baseline)
    assert project_score(inferior) == 2 * project_score(baseline)
    assert outcome_score(inferior) * 3 == outcome_score(baseline) * 2
    print('Deterministic example with an illustrative baseline, not the pending verifier')
    print('case                budget  project wins  distinct outcomes')
    for name, run in [('Baseline', baseline), ('Pure relabeling', relabeled), ('Inferior policy', inferior)]:
        budget = sum(cost for _, _, cost in run['events'])
        print(f'{name:18} {budget:6d} {project_score(run):13d} {outcome_score(run):18d}')
    print('Pure relabeling: 200% more project wins with identical outcomes, delivery times, and costs.')
    print('Inferior policy: 100% more project wins despite one-third fewer outcomes at the same budget.')


if __name__ == '__main__':
    main()
