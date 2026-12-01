from fractions import Fraction
from math import log, sqrt


def main():
    # Cells are (focus goal met, social-contact goal met): 00, 01, 10, 11.
    cells = ((0, 0), (0, 1), (1, 0), (1, 1))
    control = (800, 1600, 400, 1200)
    treatment = (400, 400, 1600, 1600)
    n = sum(control)
    assert n == sum(treatment)

    def means(counts):
        return tuple(Fraction(sum(count * cell[j] for count, cell in zip(counts, cells)), n) for j in range(2))

    c = means(control)
    t = means(treatment)
    focus, contact = (t[j] - c[j] for j in range(2))
    assert (focus, contact) == (Fraction(2, 5), Fraction(-1, 5))
    boundary = -contact / (focus - contact)
    assert boundary == Fraction(1, 3)

    def effect(w):
        return w * focus + (1 - w) * contact

    print(f'Synthetic randomized-study fixture: {n} per arm; identical counts for both scoring rules')
    print(f'Focus attainment: {float(c[0]):.2f} to {float(t[0]):.2f}; effect {float(focus):+.2f}')
    print(f'Social-contact attainment: {float(c[1]):.2f} to {float(t[1]):.2f}; effect {float(contact):+.2f}')
    print(f'Composite effect is positive exactly when the focus weight exceeds {boundary}')
    # For two fixed scores in [0, 1], a Hoeffding union bound gives this
    # simultaneous 95 percent radius under independent sampling within and across arms.
    radius = sqrt(log(80) / n)
    for w, expected in ((Fraction(1, 4), Fraction(-1, 20)), (Fraction(3, 4), Fraction(1, 4))):
        result = effect(w)
        assert result == expected
        value = float(result)
        lo, hi = value - radius, value + radius
        assert hi < 0 if result < 0 else lo > 0
        print(f'Focus weight {w}: effect {value:+.3f}; illustrative 95 percent simultaneous interval [{lo:+.3f}, {hi:+.3f}]')
    print('PASS: changing only the goal weights reverses the wellbeing verdict')


if __name__ == '__main__':
    main()
