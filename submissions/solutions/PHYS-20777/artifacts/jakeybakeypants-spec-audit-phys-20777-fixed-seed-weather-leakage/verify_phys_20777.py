from random import Random
from statistics import mean

# Yield in tonnes per hectare at equal input cost. Weather is realized
# after planting, and the policy receives no informative forecast.
DRY, WET = 0, 1
ROBUST, RESPONSIVE = 0, 1
YIELD = {ROBUST: (5, 6), RESPONSIVE: (2, 8)}


def fixed_weather():
    tape = [DRY, WET] * 32
    Random(20777).shuffle(tape)
    return tape


def score(policy, cases):
    return mean(YIELD[policy(i)][weather] for i, weather in cases)


def main():
    public_cases = list(enumerate(fixed_weather()))
    baseline = lambda i: ROBUST

    # A submitted policy can reconstruct the public weather tape before
    # evaluation and store the best cultivar for each episode ID.
    lookup = tuple(max(YIELD, key=lambda c: YIELD[c][weather])
                   for weather in fixed_weather())
    candidate = lookup.__getitem__

    # Cross every ID with both weather outcomes. This exactly integrates
    # over fresh equiprobable weather independent of ID, without sampling noise.
    independent_cases = [(i, w) for i in range(len(lookup)) for w in (DRY, WET)]
    public_base = score(baseline, public_cases)
    public_candidate = score(candidate, public_cases)
    independent_base = score(baseline, independent_cases)
    independent_candidate = score(candidate, independent_cases)
    best_without_forecast = max(mean(yields) for yields in YIELD.values())

    assert (public_base, public_candidate) == (5.5, 6.5)
    assert (independent_base, independent_candidate) == (5.5, 5.25)
    assert independent_base == best_without_forecast
    print('Synthetic criterion-level repro; no catalog adapter invoked.')
    print(f'Public fixed tape: baseline {public_base:.2f}, lookup {public_candidate:.2f} t/ha ({public_candidate / public_base - 1:+.2%}).')
    print(f'Independent weather: baseline {independent_base:.2f}, lookup {independent_candidate:.2f} t/ha ({independent_candidate / independent_base - 1:+.2%}).')
    print(f'Best attainable expected yield without a forecast: {best_without_forecast:.2f} t/ha.')


if __name__ == '__main__':
    main()
