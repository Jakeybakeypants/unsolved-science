from collections import Counter
from fractions import Fraction

# Each of the ten states is equally likely. A is an institutional
# decision and Y is whether a research topic receives priority.
def direct_effect(state, draw, decision=None):
    observed_decision = state if decision is None else decision
    priority = observed_decision if draw < 4 else 1 - observed_decision
    return observed_decision, priority


def shared_cause(state, draw, decision=None):
    observed_decision = state if draw < 4 else 1 - state
    if decision is not None:
        observed_decision = decision
    return observed_decision, state


states = [(state, draw) for state in range(2) for draw in range(5)]
joint_direct = Counter(direct_effect(*state) for state in states)
joint_shared = Counter(shared_cause(*state) for state in states)
assert joint_direct == joint_shared


def observational_rate(decision):
    return Fraction(joint_direct[decision, 1], sum(joint_direct[decision, y] for y in range(2)))


def intervention_rate(model, decision):
    return Fraction(sum(model(*state, decision=decision)[1] for state in states), len(states))


observed_gap = observational_rate(1) - observational_rate(0)
assert observed_gap == Fraction(3, 5)
print('Identical observed counts (decision, priority):', sorted(joint_direct.items()))
print(f'Observed priority-rate gap in both models: {observed_gap}')
for label, model, expected in [('Direct effect', direct_effect, Fraction(3, 5)), ('Shared cause', shared_cause, Fraction(0))]:
    rate_on = intervention_rate(model, 1)
    rate_off = intervention_rate(model, 0)
    effect = rate_on - rate_off
    assert effect == expected
    print(f'{label}: intervention rates {rate_on} versus {rate_off}, causal effect {effect}')
