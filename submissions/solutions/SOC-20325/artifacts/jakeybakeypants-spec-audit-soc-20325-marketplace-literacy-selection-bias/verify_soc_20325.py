from fractions import Fraction as F


def bernoulli(p):
    return ((0, 1 - p), (1, p))


def observed_joint(treatment_probability, outcome_probability):
    joint = {(t, y): F(0) for t in (0, 1) for y in (0, 1)}
    for u, p_u in bernoulli(F(1, 2)):
        for t, p_t in bernoulli(treatment_probability(u)):
            for y, p_y in bernoulli(outcome_probability(t, u)):
                joint[t, y] += p_u * p_t * p_y
    return joint


def observed_risk(joint, t):
    return joint[t, 1] / (joint[t, 0] + joint[t, 1])


def causal_risk_difference(outcome_probability):
    return sum(p_u * (outcome_probability(1, u) - outcome_probability(0, u))
               for u, p_u in bernoulli(F(1, 2)))


def randomized_outcome(t, u):
    return F(8 + 9 * t, 25)


def selection_outcome(t, u):
    return F(1 + 3 * u, 5)


randomized = observed_joint(lambda u: F(1, 2), randomized_outcome)
self_selected = observed_joint(lambda u: F(1 + 3 * u, 5), selection_outcome)
assert randomized == self_selected
observed_gap = observed_risk(self_selected, 1) - observed_risk(self_selected, 0)
randomized_effect = causal_risk_difference(randomized_outcome)
selection_effect = causal_risk_difference(selection_outcome)
assert observed_gap == randomized_effect == F(9, 25)
assert selection_effect == 0
print('Identical observable joint probabilities:', {k: str(v) for k, v in randomized.items()})
print(f'Observed success rates: {observed_risk(self_selected, 1):.0%} among participants and {observed_risk(self_selected, 0):.0%} among nonparticipants')
print(f'Observed difference: {100 * observed_gap:.0f} percentage points in both models')
print(f'Causal effect: {100 * randomized_effect:.0f} percentage points in the randomized model and {100 * selection_effect:.0f} in the selection model')
