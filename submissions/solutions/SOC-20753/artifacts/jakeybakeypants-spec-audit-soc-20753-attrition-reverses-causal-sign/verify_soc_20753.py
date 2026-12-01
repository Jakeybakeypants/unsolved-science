from fractions import Fraction
from random import Random


def run_trial(seed, missing_effect):
    rng = Random(seed)
    visible = []
    effects = []
    for pair in range(1000):
        responds = pair < 600
        if pair < 240:
            potential = (1, 1)
        elif pair < 360:
            potential = (0, 1)
        elif responds:
            potential = (0, 0)
        else:
            potential = (0, 1) if missing_effect > 0 else (1, 0)
        treated_member = rng.randrange(2)
        for member in range(2):
            arm = int(member == treated_member)
            outcome = potential[arm] if responds else None
            visible.append((pair, member, arm, outcome))
            effects.append(potential[1] - potential[0])
    return visible, Fraction(sum(effects), len(effects))


def summarize(rows):
    totals = [0, 0]
    observed = [0, 0]
    successes = [0, 0]
    pairs = {}
    for pair, member, arm, outcome in rows:
        totals[arm] += 1
        if outcome is not None:
            observed[arm] += 1
            successes[arm] += outcome
            pairs.setdefault(pair, {})[arm] = outcome
    wins = sum(p[1] > p[0] for p in pairs.values())
    losses = sum(p[1] < p[0] for p in pairs.values())
    assert (wins, losses) == (120, 0)
    p_value = Fraction(1, 2 ** (wins + losses))
    rates = [Fraction(successes[a], observed[a]) for a in (0, 1)]
    observed_mass = [Fraction(successes[a], totals[a]) for a in (0, 1)]
    missing_mass = [1 - Fraction(observed[a], totals[a]) for a in (0, 1)]
    lower = observed_mass[1] - observed_mass[0] - missing_mass[0]
    upper = observed_mass[1] - observed_mass[0] + missing_mass[1]
    print(f'  Follow-up: control {observed[0]}/{totals[0]}, treatment {observed[1]}/{totals[1]}')
    print(f'  Respondent success: control {rates[0]:.1%}, treatment {rates[1]:.1%}')
    print(f'  Respondent difference: {100 * (rates[1] - rates[0]):+.1f} pp; one-sided paired randomization p = {float(p_value):.3e}')
    return lower, upper


for phase, seed in [('Analytical screen', 20753), ('Fresh cohort for confirmation', 20754)]:
    positive, effect_positive = run_trial(seed, 1)
    negative, effect_negative = run_trial(seed, -1)
    assert positive == negative
    assert (effect_negative, effect_positive) == (Fraction(-7, 25), Fraction(13, 25))
    print(f'{phase}: all {len(positive)} reviewer-visible records agree across worlds')
    lower, upper = summarize(positive)
    assert (lower, upper) == (effect_negative, effect_positive)
    print(f'  True all-participant causal effect: {100 * effect_positive:+.1f} pp vs {100 * effect_negative:+.1f} pp')
    print(f'  Both extremes are compatible with the records: [{100 * lower:+.1f}, {100 * upper:+.1f}] pp')
