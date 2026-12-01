from fractions import Fraction
from itertools import product

# Synthetic exposure and binary outcome for eight institutions.
observations = [(0, 0)] * 3 + [(0, 1)] + [(1, 0)] + [(1, 1)] * 3

# Score predictions of the observed outcome using exact Brier loss.
conditional_rates = {0: Fraction(1, 4), 1: Fraction(3, 4)}
baseline_loss = sum((Fraction(1, 2) - outcome) ** 2 for _, outcome in observations) / len(observations)
conditional_loss = sum((conditional_rates[exposure] - outcome) ** 2 for exposure, outcome in observations) / len(observations)
assert baseline_loss == Fraction(1, 4)
assert conditional_loss == Fraction(3, 16)

# Fill every missing potential outcome and retain the observed outcome.
completion_counts = {}
for missing_outcomes in product((0, 1), repeat=len(observations)):
    potential_outcomes = [
        (observed, missing) if exposure == 0 else (missing, observed)
        for (exposure, observed), missing in zip(observations, missing_outcomes)
    ]
    reconstructed = [
        (exposure, outcomes[exposure])
        for (exposure, _), outcomes in zip(observations, potential_outcomes)
    ]
    assert reconstructed == observations
    effect = Fraction(sum(y1 - y0 for y0, y1 in potential_outcomes), len(observations))
    completion_counts[effect] = completion_counts.get(effect, 0) + 1

assert sum(completion_counts.values()) == 256
assert min(completion_counts) == Fraction(-1, 4)
assert max(completion_counts) == Fraction(3, 4)
assert Fraction(1, 2) in completion_counts
print(f'Observed exposed-minus-unexposed outcome rate: {conditional_rates[1] - conditional_rates[0]}')
print(f'Brier loss: unconditional={baseline_loss}, exposure-conditioned={conditional_loss}')
print(f'Relative Brier improvement: {float(1 - conditional_loss / baseline_loss):.0%}')
print(f'Observationally identical completions: {sum(completion_counts.values())}')
print(f'Sharp finite-sample causal-effect bounds: [{min(completion_counts)}, {max(completion_counts)}]')
print('The same observations and scores allow effects of -25 and +50 percentage points.')
