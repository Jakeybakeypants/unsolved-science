from collections import Counter
from fractions import Fraction

ROLES = {'imam': 7, 'murshida': 9, 'other religious leader': 11}


def make_world(confounded):
    observed = Counter()
    effects = Counter()
    for role, baseline in ROLES.items():
        for trained in (0, 1):
            # Probabilities are in twentieths. Each assignment group has 400 people.
            p0 = baseline + (8 if confounded and trained else 0)
            p1 = baseline + (-4 if confounded and not trained else 4)
            for y0 in (0, 1):
                for y1 in (0, 1):
                    count = (p0 if y0 else 20 - p0) * (p1 if y1 else 20 - p1)
                    outcome = y1 if trained else y0
                    observed[role, trained, outcome] += count
                    effects[role] += count * (y1 - y0)
    return observed, effects


def rate(table, role, trained):
    passed = table[role, trained, 1]
    return Fraction(passed, passed + table[role, trained, 0])


def pp(value):
    return f'{float(100 * value):+.1f} pp'


def main():
    table, beneficial = make_world(False)
    alternate_table, harmful = make_world(True)
    assert table == alternate_table
    total = sum(table.values())
    print(f'Exact same role-by-training-by-outcome counts in both worlds (N={total}).')
    for role in ROLES:
        trained_rate = rate(table, role, 1)
        untrained_rate = rate(table, role, 0)
        delta = trained_rate - untrained_rate
        effect_a = Fraction(beneficial[role], 800)
        effect_b = Fraction(harmful[role], 800)
        assert delta == effect_a == -effect_b == Fraction(1, 5)
        print(f'{role}: trained pass {trained_rate:.0%}, untrained pass {untrained_rate:.0%}; observed gap {pp(delta)}; causal effects {pp(effect_a)} and {pp(effect_b)}')
    observed_y1 = sum(table[role, 1, 1] for role in ROLES)
    observed_y0 = sum(table[role, 0, 1] for role in ROLES)
    n_trained = sum(table[role, 1, y] for role in ROLES for y in (0, 1))
    n_untrained = total - n_trained
    lower = Fraction(observed_y1 - observed_y0 - n_trained, total)
    upper = Fraction(observed_y1 - observed_y0 + n_untrained, total)
    assert (lower, upper) == (Fraction(-2, 5), Fraction(3, 5))
    print(f'Sharp causal-effect bounds from these observations alone: [{pp(lower)}, {pp(upper)}].')


if __name__ == '__main__':
    main()
