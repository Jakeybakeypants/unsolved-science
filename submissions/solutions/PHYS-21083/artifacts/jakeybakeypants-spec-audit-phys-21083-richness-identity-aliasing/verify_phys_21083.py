from itertools import combinations
from math import sqrt
from statistics import mean


def predict(year, species, richness_effect, species_c_effect):
    return 10 + year / 10 + richness_effect * (len(species) - 1) + species_c_effect * ('C' in species)


def rmse(predictions, observations):
    return sqrt(mean((prediction - observation) ** 2 for prediction, observation in zip(predictions, observations, strict=True)))


def standardized_effect(year, model):
    singleton_mean = mean(predict(year, species, *model) for species in combinations('ABC', 1))
    pair_mean = mean(predict(year, species, *model) for species in combinations('ABC', 2))
    return pair_mean - singleton_mean


def main():
    years = range(1, 16)
    observed_mixtures = ('A', 'B', 'AC', 'BC')
    observed_rows = [(year, species) for year in years for species in observed_mixtures]
    richness_model = (1, 0)
    identity_model = (-2, 3)
    observations = [predict(year, species, *richness_model) for year, species in observed_rows]
    baseline = [10.5 + year / 10 for year, species in observed_rows]
    baseline_rmse = rmse(baseline, observations)
    print(f'Synthetic benchmark with {len(observed_rows)} plot-year observations')
    print(f'Baseline RMSE: {baseline_rmse:.3f}')
    for name, model in [('Positive richness model', richness_model), ('Species identity model', identity_model)]:
        predictions = [predict(year, species, *model) for year, species in observed_rows]
        score = rmse(predictions, observations)
        effects = [standardized_effect(year, model) for year in years]
        effect = mean(effects)
        print(f'{name}: RMSE {score:.3f}, composition-standardized pair-minus-singleton effect {effect:+.3f}')
        assert score < baseline_rmse
        expected_effect = 1 if model == richness_model else -1
        assert all(abs(value - expected_effect) < 1e-12 for value in effects)
    assert abs(baseline_rmse - 0.5) < 1e-12


if __name__ == '__main__':
    main()
