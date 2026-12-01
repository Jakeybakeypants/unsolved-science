from fractions import Fraction

N = 100
TREATED = 1
CONTROL = 0
PRE0, PRE1, POST = range(3)


def make_world(treated_post_without_program):
    observed = []
    treated_effects = []
    for group in (CONTROL, TREATED):
        for person in range(N):
            for period in (PRE0, PRE1, POST):
                exposed = group == TREATED and period == POST
                threshold_without = (40, 45, 50)[period]
                if exposed:
                    threshold_without = treated_post_without_program
                without_program = int(person < threshold_without)
                outcome = int(person < 70) if exposed else without_program
                observed.append((group, person, period, int(exposed), outcome))
                if exposed:
                    treated_effects.append(outcome - without_program)
    return tuple(observed), Fraction(sum(treated_effects), len(treated_effects))


def rate(panel, group, period):
    outcomes = [y for g, person, t, exposed, y in panel if g == group and t == period]
    return Fraction(sum(outcomes), len(outcomes))


def did(panel, before, after):
    return (rate(panel, TREATED, after) - rate(panel, TREATED, before)
            - rate(panel, CONTROL, after) + rate(panel, CONTROL, before))


def pp(value):
    return f'{float(100 * value):+.0f} percentage points'


def main():
    positive_panel, positive_att = make_world(50)
    negative_panel, negative_att = make_world(90)
    assert positive_panel == negative_panel
    placebo = did(positive_panel, PRE0, PRE1)
    estimate = did(positive_panel, PRE1, POST)
    assert placebo == did(negative_panel, PRE0, PRE1) == 0
    assert estimate == did(negative_panel, PRE1, POST) == Fraction(1, 5)
    assert positive_att == Fraction(1, 5)
    assert negative_att == Fraction(-1, 5)
    print(f'Identical observed person-period rows: {len(positive_panel)}')
    print(f'Pre-period placebo contrast in both worlds: {pp(placebo)}')
    print(f'Observed post-period difference-in-differences in both worlds: {pp(estimate)}')
    print(f'True effect on treated participants in world A: {pp(positive_att)}')
    print(f'True effect on treated participants in world B: {pp(negative_att)}')
    print(f'Gap between causal effects: {pp(positive_att - negative_att)}')


if __name__ == '__main__':
    main()
