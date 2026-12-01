from fractions import Fraction
from math import sqrt

# Synthetic cohorts, not data from the cited paper.
# Rows contain counts for potential outcomes (Y0, Y1) in the order
# (0, 0), (0, 1), (1, 0), (1, 1). Rows are grouped by observed treatment.
worlds = {
    'beneficial': {1: (160, 40, 240, 60), 0: (250, 50, 150, 50)},
    'harmful': {1: (375, 75, 25, 25), 0: (25, 275, 25, 175)},
}


def observed(world):
    a, b, c, d = world[1]
    e, f, g, h = world[0]
    return (a + c, b + d, e + f, g + h)


def policy_risks(world):
    total = sum(sum(row) for row in world.values())
    risk0 = Fraction(sum(c + d for a, b, c, d in world.values()), total)
    risk1 = Fraction(sum(b + d for a, b, c, d in world.values()), total)
    return risk0, risk1


def main():
    assert observed(worlds['beneficial']) == observed(worlds['harmful'])
    t0, t1, c0, c1 = observed(worlds['beneficial'])
    nt, nc = t0 + t1, c0 + c1
    pt, pc = t1 / nt, c1 / nc
    naive = pt - pc
    margin = 1.96 * sqrt(pt * (1 - pt) / nt + pc * (1 - pc) / nc)
    print(f'Identical observed table: treated events={t1}/{nt}; comparator events={c1}/{nc}')
    print(f'Observed risk difference: {naive:+.1%}; nominal 95% Wald interval for the association: [{naive - margin:+.1%}, {naive + margin:+.1%}]')
    effects = {}
    for name, world in worlds.items():
        risk0, risk1 = policy_risks(world)
        effects[name] = risk1 - risk0
        print(f'{name}: universal comparator risk={float(risk0):.1%}; universal treatment risk={float(risk1):.1%}; causal risk difference={float(effects[name]):+.1%}')
    assert effects == {'beneficial': Fraction(-3, 10), 'harmful': Fraction(3, 10)}
    # With binary outcomes and consistency alone, the two missing event
    # counts can independently range from zero to their respective group sizes.
    lower = Fraction(t1 - c1 - nt, nt + nc)
    upper = Fraction(t1 - c1 + nc, nt + nc)
    assert (lower, upper) == (Fraction(-3, 5), Fraction(2, 5))
    print(f'Sharp cohort causal bounds from observed data alone: [{float(lower):+.1%}, {float(upper):+.1%}]')


if __name__ == '__main__':
    main()
