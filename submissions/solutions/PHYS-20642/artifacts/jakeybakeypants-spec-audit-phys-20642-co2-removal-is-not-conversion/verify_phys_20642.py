from math import exp, isclose

# Dilute CO2 in a well-mixed gas volume at constant carrier flow.
# Time is in minutes; all inventories are in moles of carbon.
# Feed is 1 mol/min, outlet is n/tau, and tau is 1 min.
# Both sinks take up CO2 at k*n until any storage limit is reached.
# The converter retains its product outside the gas phase. The
# absorber retains unchanged CO2 in a finite physical reservoir.
feed = 1.0
tau = 1.0
k = 9.0
capacity = 10.0
n0 = feed / (1.0 / tau + k)
active_sink = k * n0
breakthrough = capacity / active_sink


def run(t, converts):
    active = t if converts else min(t, breakthrough)
    sink_carbon = active_sink * active
    outlet_total = (n0 / tau) * active
    elapsed = t - active
    n = n0
    if elapsed > 0.0:
        # With the absorber full, dn/dt = feed - n/tau.
        decay = exp(-elapsed / tau)
        n_eq = feed * tau
        n = n_eq + (n0 - n_eq) * decay
        outlet_total += feed * elapsed + (n0 - n_eq) * (1.0 - decay)
    product = sink_carbon if converts else 0.0
    stored = 0.0 if converts else sink_carbon
    assert isclose(feed * t + n0, outlet_total + n + product + stored,
                   rel_tol=0.0, abs_tol=1e-12)
    return n / tau, outlet_total, product, stored


window = 10.0
max_outlet_gap = max(abs(run(i / 100.0, True)[0] - run(i / 100.0, False)[0])
                     for i in range(1001))
assert window < breakthrough and max_outlet_gap == 0.0
print(f'Maximum CO2 outlet-flux gap across 1001 samples: {max_outlet_gap:.3g} mol/min')
for name, converts, expected_conversion in [('converter', True, 0.9), ('absorber', False, 0.0)]:
    _, outlet_total, product, stored = run(window, converts)
    removal = 1.0 - outlet_total / (feed * window)
    conversion = product / (feed * window)
    assert isclose(removal, 0.9) and isclose(conversion, expected_conversion)
    print(f'{name}: gas-phase removal {removal:.1%}; product conversion {conversion:.1%}; '
          f'product carbon {product:.2f} mol; unchanged stored CO2 {stored:.2f} mol')
late_converter = run(20.0, True)[0]
late_absorber = run(20.0, False)[0]
assert late_absorber - late_converter > 0.89
print(f'At 20 min, outlet flux is {late_converter:.6f} vs {late_absorber:.6f} mol/min after absorber saturation.')
