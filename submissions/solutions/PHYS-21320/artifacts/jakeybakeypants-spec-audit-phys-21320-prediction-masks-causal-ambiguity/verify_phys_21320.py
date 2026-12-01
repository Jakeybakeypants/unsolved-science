from fractions import Fraction as F
from random import Random


def observed_joint(exposure_risk, outcome_risk):
    joint = {}
    for exposure in (0, 1):
        for obesity in (0, 1):
            joint[exposure, obesity] = sum(
                F(1, 2)
                * (exposure_risk[u] if exposure else 1 - exposure_risk[u])
                * (outcome_risk[u][exposure] if obesity else 1 - outcome_risk[u][exposure])
                for u in (0, 1)
            )
    return joint


def causal_risk_difference(outcome_risk):
    return sum(row[1] - row[0] for row in outcome_risk) / 2


# Each outcome row gives the risks under low and high exposure for one latent stratum.
randomized_outcomes = ((F(13, 50), F(37, 50)),) * 2
confounded_outcomes = ((F(1, 10), F(1, 10)), (F(9, 10), F(9, 10)))
randomized_joint = observed_joint((F(1, 2), F(1, 2)), randomized_outcomes)
confounded_joint = observed_joint((F(1, 5), F(4, 5)), confounded_outcomes)
assert randomized_joint == confounded_joint
joint = randomized_joint

baseline = (F(1, 2), F(1, 2))
predictor = tuple(joint[x, 1] / (joint[x, 0] + joint[x, 1]) for x in (0, 1))


def population_brier(predictions):
    return sum(prob * (predictions[x] - y) ** 2 for (x, y), prob in joint.items())


def sample_brier(predictions, sample):
    scores = tuple(float(value) for value in predictions)
    return sum((scores[x] - y) ** 2 for x, y in sample) / len(sample)


baseline_loss = population_brier(baseline)
predictor_loss = population_brier(predictor)
effect_randomized = causal_risk_difference(randomized_outcomes)
effect_confounded = causal_risk_difference(confounded_outcomes)
assert baseline_loss - predictor_loss == F(36, 625)
assert effect_randomized == F(12, 25) and effect_confounded == 0

# Integer weights sample exactly from the common observed distribution.
weighted_pairs = [pair for pair, prob in joint.items() for _ in range(int(100 * prob))]
assert len(weighted_pairs) == 100
rng = Random(21320)
sample = [rng.choice(weighted_pairs) for _ in range(20000)]
fixed_baseline = sample_brier(baseline, sample)
fixed_predictor = sample_brier(predictor, sample)
assert fixed_predictor < fixed_baseline

print('Both models give the same observational joint probabilities:')
for pair, prob in joint.items():
    print(f'  P(exposure={pair[0]}, obesity={pair[1]}) = {float(prob):.2f}')
print(f'Population Brier loss: baseline={float(baseline_loss):.4f}, predictor={float(predictor_loss):.4f}')
print(f'Fixed-seed Brier loss (n={len(sample)}): baseline={fixed_baseline:.4f}, predictor={fixed_predictor:.4f}')
print(f'Causal risk difference: randomized model={float(effect_randomized):.2f}, confounded model={float(effect_confounded):.2f}')
