from fractions import Fraction as F
from math import exp, log

# Synthetic compartment model with normalized concentrations and time.
# T' = q - (k_conversion + k_other) * T
# D' = k_conversion * T - k_dht_clearance * D
models = {
    'low conversion': (F(1, 10), F(9, 10), F(1, 5)),
    'high conversion': (F(9, 10), F(1, 10), F(9, 5)),
}

def endpoint(rates, q):
    k_conversion, k_other, k_dht_clearance = rates
    t = q / (k_conversion + k_other)
    d = k_conversion * t / k_dht_clearance
    return t, d

low, high = models.values()
# These two coefficients determine the entire steady-state dose response.
assert sum(low[:2]) == sum(high[:2]) == 1
assert low[0] / low[2] == high[0] / high[2] == F(1, 2)
inputs = [F(i, 10) for i in range(1, 101)]
reference = [endpoint(low, q) for q in inputs]
for label, rates in models.items():
    predictions = [endpoint(rates, q) for q in inputs]
    error = max(abs(a - b) for row, ref in zip(predictions, reference) for a, b in zip(row, ref))
    assert error == 0
    k_conversion, k_other, k_dht_clearance = rates
    t, d = endpoint(rates, F(1))
    flux = k_conversion * t
    fraction = k_conversion / (k_conversion + k_other)
    print(f'{label}: exact maximum endpoint error = {error} over {len(inputs)} inputs')
    print(f'  At input 1: T = {t}, DHT = {d}, conversion flux = {flux}, conversion share = {float(fraction):.0%}')
    # Hypothetical distinguishing transient: T held at 1, initial DHT zero.
    recovery = float(d) * (1 - exp(-float(k_dht_clearance)))
    print(f'  DHT at time 1 in recovery challenge = {recovery:.6f}; DHT half-life = {log(2) / float(k_dht_clearance):.6f}')
ratio = high[0] / low[0]
assert ratio == 9
print(f'Identical steady-state testosterone and DHT for every positive input; conversion flux differs by {ratio}x.')