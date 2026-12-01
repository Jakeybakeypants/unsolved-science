from collections import Counter
from fractions import Fraction


def make_world(favorable):
    rows = []
    for context, successes in [('A', (2, 8)), ('B', (3, 7))]:
        for assigned, count in enumerate(successes):
            for unit in range(10):
                observed = int(unit < count)
                if assigned == 0:
                    y0, y1 = observed, int(favorable)
                else:
                    y0, y1 = int(not favorable), observed
                rows.append((context, assigned, y0, y1))
    return rows


def observations(rows):
    return Counter((context, assigned, (y0, y1)[assigned])
                   for context, assigned, y0, y1 in rows)


def observed_risk(table, context, assigned):
    successes = table[context, assigned, 1]
    return Fraction(successes, successes + table[context, assigned, 0])


def causal_effect(rows, context=None):
    differences = [y1 - y0 for group, _, y0, y1 in rows
                   if context is None or group == context]
    return Fraction(sum(differences), len(differences))


def main():
    positive = make_world(True)
    negative = make_world(False)
    table = observations(positive)
    assert table == observations(negative)
    print(f'Identical observed counts in all {len(table)} context-by-assignment-by-outcome cells.')
    for context in ('A', 'B'):
        association = observed_risk(table, context, 1) - observed_risk(table, context, 0)
        benefit = causal_effect(positive, context)
        harm = causal_effect(negative, context)
        assert association > 0 and benefit > 0 > harm
        print(f'Context {context}: observed risk difference {association}; causal effects {benefit} and {harm}.')
    benefit = causal_effect(positive)
    harm = causal_effect(negative)
    assert (benefit, harm) == (Fraction(3, 4), Fraction(-1, 4))
    print(f'Pooled causal effects: {benefit} and {harm}; gap {benefit - harm} on the probability scale.')


if __name__ == '__main__':
    main()
