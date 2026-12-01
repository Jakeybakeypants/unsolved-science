from fractions import Fraction
from itertools import product

PAIR_COUNT = 12
WORLD_PROFILES = {
    'broad skill gains': (9, 8, 8, 8),
    'one strong solver': (9, 1, 1, 1),
}


def average(values):
    return Fraction(sum(values), len(values))


def classroom_world(profile):
    records = []
    effects = []
    for pair_id in range(PAIR_COUNT):
        offset = pair_id % 2
        # Both teams in a pair have the same potential outcomes in this fixture.
        # One possible realization of within-pair assignment is used in both worlds.
        for team_id in range(2):
            treated = team_id == pair_id % 2
            baseline = (4 + offset,) * 4
            control_post = (5 + offset,) * 4
            treated_post = tuple(score + offset for score in profile)
            post = treated_post if treated else control_post
            # A shared deliverable can be determined by its strongest solver.
            records.append((pair_id, treated, max(baseline), max(post)))
            effects.extend(t - c for t, c in zip(treated_post, control_post))
    return records, effects


def team_randomization_test(records):
    gains = {(pair, treated): post - pre for pair, treated, pre, post in records}
    contrasts = [gains[pair, True] - gains[pair, False] for pair in range(PAIR_COUNT)]
    observed = abs(sum(contrasts))
    extreme = sum(
        abs(sum(sign * delta for sign, delta in zip(signs, contrasts))) >= observed
        for signs in product((-1, 1), repeat=PAIR_COUNT)
    )
    return average(contrasts), Fraction(extreme, 2 ** PAIR_COUNT)


broad_records, broad_effects = classroom_world(WORLD_PROFILES['broad skill gains'])
solver_records, solver_effects = classroom_world(WORLD_PROFILES['one strong solver'])
assert broad_records == solver_records
team_effect, p_value = team_randomization_test(broad_records)
assert (team_effect, p_value) == (4, Fraction(1, 2048))
assert (average(broad_effects), average(solver_effects)) == (Fraction(13, 4), -2)
print(f'Identical team-level pre/post records in both worlds: {len(broad_records)} teams')
print(f'Team gain contrast: {float(team_effect):+.2f} points; exact two-sided paired randomization p = {float(p_value):.9f}')
for label, effects in [('Broad skill gains', broad_effects), ('One strong solver', solver_effects)]:
    harmed = Fraction(sum(effect < 0 for effect in effects), len(effects))
    print(f'{label}: mean learner causal effect = {float(average(effects)):+.2f} points; learners harmed = {float(harmed):.0%}')
