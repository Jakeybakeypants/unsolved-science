from fractions import Fraction as F
from math import log2

# S: settlement, A: local agouti presence, R: recorded agouti remains.
# Both models use the same detection probability and no false positives.
states = (0, 1)
detection = F(3, 4)
low, high = F(1, 5), F(4, 5)


def bern(p, bit):
    return p if bit else 1 - p


def presence_given_settlement(s):
    return (F(8, 25), F(17, 25))[s]


def latent_joint(model, s, a):
    if model == 'causal':
        return F(1, 2) * bern(presence_given_settlement(s), a)
    # A favorable habitat increases both settlement and agouti presence.
    # Settlement has no causal effect on agoutis in this model.
    return sum(F(1, 2) * bern(p, s) * bern(p, a) for p in (low, high))


def observed_joint(model):
    return {(s, r): sum(latent_joint(model, s, a) * bern(a * detection, r)
                        for a in states)
            for s in states for r in states}


def intervention_presence(model, s):
    if model == 'causal':
        return presence_given_settlement(s)
    return (low + high) / 2


def expected_log_loss(joint, predictions):
    return -sum(float(p) * log2(float(bern(predictions[s], r)))
                for (s, r), p in joint.items())


causal = observed_joint('causal')
habitat = observed_joint('habitat')
assert sum(causal.values()) == sum(habitat.values()) == 1
assert all(p > 0 for p in causal.values())
assert causal == habitat
predictions = {s: causal[s, 1] / sum(causal[s, r] for r in states)
               for s in states}
prevalence = sum(causal[s, 1] for s in states)
baseline = {s: prevalence for s in states}
causal_loss = expected_log_loss(causal, predictions)
habitat_loss = expected_log_loss(habitat, predictions)
gain = expected_log_loss(causal, baseline) - habitat_loss
causal_effect = intervention_presence('causal', 1) - intervention_presence('causal', 0)
habitat_effect = intervention_presence('habitat', 1) - intervention_presence('habitat', 0)
assert predictions == {0: F(6, 25), 1: F(51, 100)}
assert causal_loss == habitat_loss and gain > 0
assert causal_effect == F(9, 25) and habitat_effect == 0
print('Exact joint total variation:', sum(abs(causal[k] - habitat[k]) for k in causal) / 2)
print('Remains probabilities by settlement:', {s: str(p) for s, p in predictions.items()})
print(f'Expected log loss: causal={causal_loss:.9f}, habitat-only={habitat_loss:.9f} bits per site')
print(f'Habitat-only gain over settlement-blind baseline: {gain:.9f} bits per site')
print('Causal effect on agouti presence: causal model =', causal_effect, '; habitat-only model =', habitat_effect)
print('Synthetic specification witness; no catalog verifier or baseline was invoked.')
