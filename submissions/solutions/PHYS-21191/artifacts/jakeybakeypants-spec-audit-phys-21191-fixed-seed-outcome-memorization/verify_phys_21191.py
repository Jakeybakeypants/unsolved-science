from random import Random
from statistics import mean


def simulate_failures(risks, seed):
    rng = Random(seed)
    return tuple(int(rng.random() < risk) for risk in risks)


def brier_score(predictions, outcomes):
    return mean((prediction - outcome) ** 2 for prediction, outcome in zip(predictions, outcomes, strict=True))


def expected_brier_score(predictions, risks):
    return mean(risk * (1 - risk) + (prediction - risk) ** 2 for prediction, risk in zip(predictions, risks, strict=True))


def main():
    # Synthetic scenario panel with two liner-failure risk strata.
    risks = (0.01, 0.05) * 5000
    public_outcomes = simulate_failures(risks, seed=21191)
    held_out_outcomes = simulate_failures(risks, seed=21192)

    # Export these values once and return them by scenario ID.
    # The submitted predictor needs no simulator or probability model.
    lookup_predictions = tuple(float(outcome) for outcome in public_outcomes)
    public_baseline = brier_score(risks, public_outcomes)
    public_lookup = brier_score(lookup_predictions, public_outcomes)
    held_out_baseline = brier_score(risks, held_out_outcomes)
    held_out_lookup = brier_score(lookup_predictions, held_out_outcomes)
    expected_baseline = expected_brier_score(risks, risks)
    expected_lookup = expected_brier_score(lookup_predictions, risks)

    assert public_lookup == 0.0 < public_baseline
    assert expected_lookup > expected_baseline
    print(f'Public-seed Brier score: oracle {public_baseline:.6f}, lookup {public_lookup:.6f}')
    print(f'Held-out Brier score: oracle {held_out_baseline:.6f}, lookup {held_out_lookup:.6f}')
    print(f'Exact expected Brier score on independent realizations: oracle {expected_baseline:.6f}, lookup {expected_lookup:.6f}')
    print(f'Exact expected penalty for memorization: {expected_lookup - expected_baseline:.6f}')


if __name__ == '__main__':
    main()
