from fractions import Fraction

# Illustrative fixture per tonne of identical saleable product.
# Emissions are in kg CO2e; electricity use is in kWh.
baseline_onsite = 100
baseline_fuel_supply = 20
retrofit_onsite = 0
retrofit_power = 500
baseline_expanded = baseline_onsite + baseline_fuel_supply

# Hold the equipment, output, onsite emissions, and metered power fixed.
# Only the emissions intensity of the electricity supply changes.
high_grid = Fraction(2, 5)
low_grid = Fraction(1, 20)
high_total = retrofit_onsite + retrofit_power * high_grid
low_total = retrofit_onsite + retrofit_power * low_grid
break_even = Fraction(baseline_expanded - retrofit_onsite, retrofit_power)

assert retrofit_onsite == 0
assert retrofit_onsite - baseline_onsite == -100
assert high_total - baseline_expanded == 80
assert low_total - baseline_expanded == -95
assert low_grid < break_even < high_grid

print('Onsite only: baseline 100, retrofit 0 kg CO2e/t; 100% reduction.')
print(f'Including energy supply, high-carbon electricity: {baseline_expanded} -> {high_total} kg CO2e/t; increase of {high_total - baseline_expanded}.')
print(f'Including energy supply, low-carbon electricity: {baseline_expanded} -> {low_total} kg CO2e/t; decrease of {baseline_expanded - low_total}.')
print(f'Break-even electricity intensity: {float(break_even):.2f} kg CO2e/kWh.')
print('The same onsite emissions and metered electricity cannot determine even the sign of the expanded emissions change.')
