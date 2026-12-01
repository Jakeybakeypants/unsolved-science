from fractions import Fraction as F

# A=0 and A=1 are abstract surgical strategies. Y=1 is an adverse event.
# Each of two unobserved risk strata has population weight one half.
p_a1 = (F(9, 10), F(1, 10))
worlds = {
    'benefit': ((F(20, 100), F(10, 100)), (F(20, 100), F(10, 100))),
    'harm': ((F(2, 100), F(7, 100)), (F(22, 100), F(37, 100))),
}


def observed_joint(risk):
    joint = {(a, y): F(0) for a in range(2) for y in range(2)}
    for u, p in enumerate(p_a1):
        for a, weight in enumerate((1 - p, p)):
            r = risk[u][a]
            joint[a, 0] += weight * (1 - r) / 2
            joint[a, 1] += weight * r / 2
    return joint


def replay_loss(joint, action):
    # Matching-action inverse weighting with the marginal logged propensity.
    propensity = joint[action, 0] + joint[action, 1]
    return joint[action, 1] / propensity


def intervention_loss(risk, action):
    return sum(row[action] for row in risk) / 2


baseline, candidate = 0, 1
joints = {name: observed_joint(risk) for name, risk in worlds.items()}
assert joints['benefit'] == joints['harm']
joint = joints['benefit']
assert sum(joint.values()) == 1
print('Identical observable counts per 2000 cases in both worlds:')
for a in range(2):
    print(f'  A={a}: Y=0 {joint[a, 0] * 2000}, Y=1 {joint[a, 1] * 2000}')

public_loss = replay_loss(joint, baseline)
candidate_loss = replay_loss(joint, candidate)
assert public_loss - candidate_loss == F(1, 10)
print(f'Replay adverse-event loss: baseline={public_loss}, candidate={candidate_loss}')
print('Candidate beats the baseline by 10 percentage points in both worlds.')

expected_deltas = {'benefit': -F(1, 10), 'harm': F(1, 10)}
for name, risk in worlds.items():
    base = intervention_loss(risk, baseline)
    cand = intervention_loss(risk, candidate)
    delta = cand - base
    assert delta == expected_deltas[name]
    print(f'{name}: intervention baseline={base}, candidate={cand}, candidate-minus-baseline={float(delta):+.1%}')
print('The observable distribution is identical, but the causal effect reverses sign.')
