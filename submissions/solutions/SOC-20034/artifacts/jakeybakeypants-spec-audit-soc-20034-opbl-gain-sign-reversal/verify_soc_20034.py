from math import comb
from statistics import mean


def make_world(effect, selection_gap):
    rows = []
    for assigned in (0, 1):
        for j in range(20):
            pre = 40 + j
            untreated = pre + j % 5 - 2 + assigned * selection_gap
            treated = untreated + effect
            assert 0 <= untreated <= 100 and 0 <= treated <= 100
            observed = treated if assigned else untreated
            rows.append((assigned, pre, observed, untreated, treated))
    return rows


positive = make_world(10, 0)
negative = make_world(-10, 20)
observed = [row[:3] for row in positive]
assert observed == [row[:3] for row in negative]
assert sorted(pre for arm, pre, post in observed if arm) == sorted(
    pre for arm, pre, post in observed if not arm
)
control = [post - pre for arm, pre, post in observed if not arm]
opbl = [post - pre for arm, pre, post in observed if arm]
contrast = mean(opbl) - mean(control)
assert contrast == 10 and min(opbl) > max(control)
# With exchangeable labels, only the observed split and its reverse
# attain an absolute mean difference at least this large.
nominal_p = 2 / comb(40, 20)
effects = [mean(treated - untreated for _, _, _, untreated, treated in world)
           for world in (positive, negative)]
assert effects == [10, -10]
print('Identical observed assignment, pretest and posttest rows: 40')
print(f'Observed gain advantage: {contrast:+.1f} points')
print(f'Two-sided permutation p under label exchangeability: {nominal_p:.3e}')
print('Label exchangeability is not established by matching baseline scores.')
print(f'True average effects compatible with the same rows: {effects[0]:+.1f}, {effects[1]:+.1f} points')
