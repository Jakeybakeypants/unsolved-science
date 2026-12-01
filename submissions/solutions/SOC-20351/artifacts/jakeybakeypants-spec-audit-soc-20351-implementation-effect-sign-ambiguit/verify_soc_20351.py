def observed_table(world):
    return tuple(sum(a == arm and (y1 if a else y0) == outcome
                     for a, y0, y1 in world)
                 for arm, outcome in ((0, 0), (0, 1), (1, 0), (1, 1)))


def build_world(missing_y0_treated, missing_y1_control):
    rows = []
    for arm, observed, count in ((0, 0, 30), (0, 1, 20), (1, 0, 20), (1, 1, 30)):
        row = (1, missing_y0_treated, observed) if arm else (0, observed, missing_y1_control)
        rows.extend([row] * count)
    return rows


def effect_pp(world):
    return 100 * sum(y1 - y0 for _, y0, y1 in world) / len(world)


def main():
    positive = build_world(0, 1)
    negative = build_world(1, 0)
    observed_positive = [row[2] if row[0] else row[1] for row in positive]
    observed_negative = [row[2] if row[0] else row[1] for row in negative]
    assert [row[0] for row in positive] == [row[0] for row in negative]
    assert observed_positive == observed_negative
    c0, c1, t0, t1 = observed_table(positive)
    gap_pp = 100 * (t1 * (c0 + c1) - c1 * (t0 + t1)) / ((t0 + t1) * (c0 + c1))
    lower = effect_pp(negative)
    upper = effect_pp(positive)
    assert (gap_pp, lower, upper) == (20, -40, 60)
    print(f'Identical observed classroom records in both worlds: support {t1}/{t0 + t1} successes, standard {c1}/{c0 + c1}.')
    print(f'Observed implementation gap: {gap_pp:+.0f} percentage points.')
    print(f'Classroom-average causal effect: {lower:+.0f} points in one world, {upper:+.0f} points in the other.')
    print('These are sharp bounds: each unobserved binary outcome is set to the endpoint that minimizes or maximizes its contribution.')


if __name__ == '__main__':
    main()
