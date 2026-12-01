from collections import defaultdict
from fractions import Fraction

H = 12
FAST = ((2, Fraction(1, 2)), (3, Fraction(1, 3)), (5, Fraction(1, 6)))
TERMINAL = ((None, Fraction(1)),)
SLOW = ((H + 1, Fraction(1, 2)), (2 * H, Fraction(1, 2)))


def history_law(horizon, gap_law):
    out = defaultdict(Fraction)

    def visit(t, history, mass):
        for gap, p in gap_law:
            if gap is None or t + gap > horizon:
                out[history] += mass * p
            else:
                visit(t + gap, history + (t + gap,), mass * p)

    visit(0, (), Fraction(1))
    assert sum(out.values()) == 1
    return out


def population_law(horizon, minority_gap_law):
    out = defaultdict(Fraction)
    for weight, gap_law in ((Fraction(1, 4), FAST), (Fraction(3, 4), minority_gap_law)):
        for history, p in history_law(horizon, gap_law).items():
            out[history] += weight * p
    assert sum(out.values()) == 1
    return out


def tv(a, b):
    return sum((abs(a.get(k, 0) - b.get(k, 0)) for k in a.keys() | b.keys()), Fraction(0)) / 2


def ever_repeat(gap_law):
    return Fraction(1, 4) + Fraction(3, 4) * sum(p for gap, p in gap_law if gap is not None)


def first_repeat_law(horizon, gap_law):
    out = defaultdict(Fraction)
    for weight, gaps in ((Fraction(1, 4), FAST), (Fraction(3, 4), gap_law)):
        for gap, p in gaps:
            out[gap if gap is not None and gap <= horizon else None] += weight * p
    return out


a = population_law(H, TERMINAL)
b = population_law(H, SLOW)
short_tv = tv(a, b)
long_tv = tv(first_repeat_law(2 * H, TERMINAL), first_repeat_law(2 * H, SLOW))
assert len(a) > 1 and a == b and short_tv == 0
assert a[()] == b[()] == Fraction(3, 4)
assert (ever_repeat(TERMINAL), ever_repeat(SLOW)) == (Fraction(1, 4), Fraction(1))
assert long_tv == Fraction(3, 4)
print(f'Follow-up through slot {H}: {len(a)} possible histories, full-history total variation = {short_tv}')
print(f'No observed repeat: terminal mixture = {a[()]}, all-repeater mixture = {b[()]}')
print(f'Intrinsic probability of ever repeating: {ever_repeat(TERMINAL)} versus {ever_repeat(SLOW)}')
print(f'Follow-up through slot {2 * H}: first-repeat total variation = {long_tv}')
