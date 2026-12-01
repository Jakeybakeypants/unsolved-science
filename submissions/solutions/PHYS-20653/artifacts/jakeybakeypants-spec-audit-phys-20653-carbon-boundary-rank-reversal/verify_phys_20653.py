def wall(thickness):
    area = 100.0
    conductivity = 0.04
    common_resistance = 0.50
    common_upfront_co2 = 3000.0
    insulation_co2_per_m3 = 100.0
    heating_degree_days = 2500.0
    years = 50
    co2_per_kwh_heat = 0.20
    u_value = 1.0 / (common_resistance + thickness / conductivity)
    assert u_value <= 0.35
    upfront = common_upfront_co2 + area * thickness * insulation_co2_per_m3
    annual_heat = u_value * area * heating_degree_days * 24 / 1000
    return upfront, upfront + years * annual_heat * co2_per_kwh_heat


baseline = wall(0.20)
candidate = wall(0.10)
for index, label in enumerate(('Upfront carbon', 'Upfront plus 50-year heating carbon')):
    change = candidate[index] - baseline[index]
    print(f'{label}: baseline={baseline[index]:.2f}, candidate={candidate[index]:.2f}, change={change:+.2f} kg CO2e ({change / baseline[index]:+.1%})')
assert candidate[0] < baseline[0]
assert candidate[1] > baseline[1]
print('Rank reversal: the same candidate beats the same baseline only when heating emissions are excluded.')
