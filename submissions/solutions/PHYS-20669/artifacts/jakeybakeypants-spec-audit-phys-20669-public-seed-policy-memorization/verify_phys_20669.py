from random import Random


def scenarios(seed, first_id):
    # Each case funds protection in one of two equally costly zones.
    # A predecision survey points to the zone at risk in 75% of cases.
    outcomes = [(zone, zone) for zone in (0, 1) for _ in range(48)]
    outcomes += [(1 - zone, zone) for zone in (0, 1) for _ in range(16)]
    Random(seed).shuffle(outcomes)
    return [(first_id + index, survey, at_risk)
            for index, (survey, at_risk) in enumerate(outcomes)]


def score(policy, cases):
    return sum(policy(case_id, survey) == at_risk
               for case_id, survey, at_risk in cases) / len(cases)


public = scenarios(20669, 0)
held_out = scenarios(20670, len(public))
assert {row[0] for row in public}.isdisjoint(row[0] for row in held_out)

# Build the table offline from the deterministic public simulator.
public_actions = {case_id: at_risk for case_id, _, at_risk in public}


def baseline(case_id, survey):
    return 0


def survey_policy(case_id, survey):
    return survey


def memorized_policy(case_id, survey):
    return public_actions.get(case_id, 0)


print('Policy                    Public   Held out')
expected = [(0.50, 0.50), (0.75, 0.75), (1.00, 0.50)]
policies = [('Constant baseline', baseline), ('Survey policy', survey_policy),
            ('Public case lookup', memorized_policy)]
for (name, policy), expected_scores in zip(policies, expected):
    scores = (score(policy, public), score(policy, held_out))
    assert scores == expected_scores
    print(f'{name:24} {scores[0]:7.1%} {scores[1]:10.1%}')

public_gain = score(memorized_policy, public) - score(baseline, public)
held_out_gain = score(memorized_policy, held_out) - score(baseline, held_out)
print(f'Lookup gain over baseline: {public_gain * 100:.0f} points public, '
      f'{held_out_gain * 100:.0f} points held out')
