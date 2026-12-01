from fractions import Fraction


def observed_score(policy, rows):
    selected = [events for timing, events in rows if policy == 'usual care' or timing == policy]
    return Fraction(sum(selected), 1000 * len(selected))


def policy_risk(timing, world):
    return Fraction(sum(group[timing] for group in world), 2000)


def main():
    # Each row represents 1000 eligible pregnancies grouped by historical timing.
    # Each column counts adverse events if everyone in that row received that timing.
    worlds = {
        'A': ({'early': 40, 'late': 200}, {'early': 20, 'late': 120}),
        'B': ({'early': 40, 'late': 0}, {'early': 300, 'late': 120}),
    }
    observed = {
        name: [('early', world[0]['early']), ('late', world[1]['late'])]
        for name, world in worlds.items()
    }
    assert observed['A'] == observed['B']
    baseline = observed_score('usual care', observed['A'])
    candidate = observed_score('early', observed['A'])
    assert baseline - candidate == Fraction(4, 100)
    print(f'Identical historical data in both worlds: {observed["A"]}; 1000 per group')
    print(f'Illustrative historical score: usual care {baseline:.1%}, early {candidate:.1%}')
    for name, world in worlds.items():
        early = policy_risk('early', world)
        late = policy_risk('late', world)
        print(f'World {name}: causal early risk {early:.1%}, causal late risk {late:.1%}, early minus usual care {early - baseline:+.1%}')
        assert (early < late) == (name == 'A')
    assert policy_risk('early', worlds['B']) - baseline == Fraction(9, 100)


if __name__ == '__main__':
    main()
