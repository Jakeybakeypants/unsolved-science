from fractions import Fraction

# Synthetic illustration, not Croatian data or a production verifier.
# A: council approval required for a specified executive decision.
# Y: at least one recorded council-executive dispute in the next year.
# Rows are (rule, observed outcome), one per jurisdiction.
observed = [(0, 0)] * 30 + [(0, 1)] * 20 + [(1, 0)] * 20 + [(1, 1)] * 30


def complete(upper):
    # Keep each observed outcome fixed and fill only its missing counterfactual.
    return [(a, y if a == 0 else int(not upper),
            y if a == 1 else int(upper)) for a, y in observed]


def project(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]


def risk(a):
    outcomes = [y for rule, y in observed if rule == a]
    return Fraction(sum(outcomes), len(outcomes))


def effect(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), len(world))


lower, upper = complete(False), complete(True)
assert project(lower) == project(upper) == observed
contrast = risk(1) - risk(0)
lo, hi = effect(lower), effect(upper)
assert (contrast, lo, hi) == (Fraction(1, 5), Fraction(-2, 5), Fraction(3, 5))
print('Identical jurisdiction-level observations in both worlds:', len(observed))
print(f'Observed dispute risk: no rule={risk(0)}, rule={risk(1)}')
print(f'Observed risk difference: {float(contrast):+.0%} (20 percentage points)')
print(f'Causal effects compatible with those rows: {float(lo):+.0%} and {float(hi):+.0%}')
print(f'Sharp lower and upper bounds without assignment assumptions: [{lo}, {hi}]')
print('Both endpoints are attained; rerunning the observational screen cannot identify the causal sign.')
