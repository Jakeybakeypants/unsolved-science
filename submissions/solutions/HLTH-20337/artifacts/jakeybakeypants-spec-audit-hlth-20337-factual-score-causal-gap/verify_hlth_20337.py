from fractions import Fraction


def mean(values):
    return sum(values) / Fraction(len(values))


def brier(rows, predict):
    return mean([(predict(action) - outcome) ** 2 for action, outcome in rows])


def causal_world(rows, missing_y0, missing_y1):
    return [(action, outcome if action == 0 else missing_y0,
             outcome if action == 1 else missing_y1)
            for action, outcome in rows]


def observed(world):
    return [(action, y1 if action == 1 else y0) for action, y0, y1 in world]


def risks(world):
    return mean([y0 for _, y0, _ in world]), mean([y1 for _, _, y1 in world])


def main():
    rows = [(0, 1)] * 20 + [(0, 0)] * 80 + [(1, 1)] * 80 + [(1, 0)] * 20
    baseline = brier(rows, lambda action: Fraction(1, 2))
    candidate = brier(rows, lambda action: Fraction(1 + 3 * action, 5))
    assert baseline == Fraction(1, 4) and candidate == Fraction(4, 25)
    print('Illustrative factual-outcome benchmark, not the pending verifier')
    print(f'Identical observed rows in both worlds: {len(rows)}')
    print(f'Brier loss: baseline={float(baseline):.2f}, candidate={float(candidate):.2f}; lower is better')
    print(f'Relative loss reduction: {float((baseline - candidate) / baseline):.0%}')
    effects = []
    for name, missing_y0, missing_y1 in [('A', 0, 1), ('B', 1, 0)]:
        world = causal_world(rows, missing_y0, missing_y1)
        assert observed(world) == rows
        p0, p1 = risks(world)
        effects.append(p1 - p0)
        print(f'World {name}: comparator relief={float(p0):.0%}, treatment relief={float(p1):.0%}, effect={100 * float(p1 - p0):+.0f} percentage points')
    assert effects == [Fraction(4, 5), Fraction(-1, 5)]


if __name__ == '__main__':
    main()
