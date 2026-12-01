from random import Random

N = 4096
PUBLIC_SEED = 21415
HOLDOUT_TRIALS = 128


def outcomes(seed, probabilities):
    rng = Random(seed)
    return [int(rng.random() < p) for p in probabilities]


def brier(forecasts, labels):
    return sum((q - y) ** 2 for q, y in zip(forecasts, labels)) / len(labels)


def expected_fresh_brier(forecasts, probabilities):
    return sum(p * (1 - p) + (q - p) ** 2 for q, p in zip(forecasts, probabilities)) / len(probabilities)


# Case IDs alternate between two materials regimes with different success rates.
probabilities = [0.75 if i % 2 == 0 else 0.25 for i in range(N)]
public_labels = outcomes(PUBLIC_SEED, probabilities)
# A frozen submission constructed offline maps each case ID to its public outcome.
lookup = tuple(public_labels)
public_base = brier(probabilities, public_labels)
public_lookup = brier(lookup, public_labels)
expected_base = expected_fresh_brier(probabilities, probabilities)
expected_lookup = expected_fresh_brier(lookup, probabilities)
total_base = total_lookup = 0.0
for trial in range(HOLDOUT_TRIALS):
    fresh_labels = outcomes(90000 + trial, probabilities)
    total_base += brier(probabilities, fresh_labels)
    total_lookup += brier(lookup, fresh_labels)

print('Brier loss, lower is better')
print(f'Public fixed seed: baseline={public_base:.6f}, lookup={public_lookup:.6f}')
print(f'Fresh outcomes, exact expected loss: baseline={expected_base:.6f}, lookup={expected_lookup:.6f}')
print(f'Fresh outcomes, mean over {HOLDOUT_TRIALS} seeds: baseline={total_base / HOLDOUT_TRIALS:.6f}, lookup={total_lookup / HOLDOUT_TRIALS:.6f}')
print(f'Exact fresh-outcome excess loss from lookup: {expected_lookup - expected_base:.6f}')
assert public_lookup == 0.0 < public_base
assert expected_base == 0.1875 and expected_lookup - expected_base >= 0.0625
assert total_lookup > total_base
