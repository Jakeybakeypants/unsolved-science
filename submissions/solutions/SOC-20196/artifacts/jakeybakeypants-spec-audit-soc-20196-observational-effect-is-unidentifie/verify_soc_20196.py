from fractions import Fraction as F
from itertools import product


def joint_distribution(exposure_probability, response_probability):
    cells = {}
    for exposure, response in product((0, 1), repeat=2):
        mass = F(0)
        for latent in (0, 1):
            p_exposure = exposure_probability(latent)
            p_response = response_probability(exposure, latent)
            mass += F(1, 2) * (p_exposure if exposure else 1 - p_exposure) * (p_response if response else 1 - p_response)
        cells[exposure, response] = mass
    return cells


def intervention_effect(response_probability):
    return sum((response_probability(1, latent) - response_probability(0, latent) for latent in (0, 1)), F(0)) / 2


causal_exposure = lambda latent: F(1, 2)
causal_response = lambda exposure, latent: F(1, 5) + F(3, 5) * exposure
confounded_exposure = lambda latent: F(1, 10) + F(4, 5) * latent
confounded_response = lambda exposure, latent: F(1, 8) + F(3, 4) * latent

causal = joint_distribution(causal_exposure, causal_response)
confounded = joint_distribution(confounded_exposure, confounded_response)
total_variation = sum(abs(causal[cell] - confounded[cell]) for cell in causal) / 2
observed_rates = [causal[a, 1] / (causal[a, 0] + causal[a, 1]) for a in (0, 1)]
effects = [intervention_effect(model) for model in (causal_response, confounded_response)]
assert total_variation == 0
assert observed_rates == [F(1, 5), F(4, 5)]
assert effects == [F(3, 5), F(0)]
print('Each joint cell (thinking indicator, response indicator): causal and confounded')
for cell in causal:
    print(cell, causal[cell], confounded[cell])
print('Observational total variation:', total_variation)
print('Observed response rates for thinking indicators 0 and 1:', *observed_rates)
print('Intervention effects on response probability (causal, confounded):', *effects)
