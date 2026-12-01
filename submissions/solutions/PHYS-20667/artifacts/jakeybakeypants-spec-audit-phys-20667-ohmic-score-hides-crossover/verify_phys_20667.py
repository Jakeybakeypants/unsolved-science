F = 96485.33212
CURRENT_DENSITY = 10000.0
CONDUCTIVITY = 5.0
PRESSURE_DIFFERENCE = 1e6
NON_OHMIC_VOLTAGE = 1.8


def membrane(thickness, hydrogen_permeability):
    area_resistance = thickness / CONDUCTIVITY
    voltage = NON_OHMIC_VOLTAGE + CURRENT_DENSITY * area_resistance
    gross_hydrogen = CURRENT_DENSITY / (2 * F)
    crossover = hydrogen_permeability * PRESSURE_DIFFERENCE / thickness
    delivered_hydrogen = gross_hydrogen - crossover
    assert delivered_hydrogen > 0
    energy = CURRENT_DENSITY * voltage / delivered_hydrogen / 1000
    return area_resistance, voltage, crossover / gross_hydrogen, energy


baseline = membrane(50e-6, 5e-14)
thinned = membrane(10e-6, 5e-14)
selective = membrane(10e-6, 1e-14)

print('Illustrative AEM electrolyzer simulation, not an official verifier run')
print('Steady state, fixed current, linear permeation, crossed hydrogen not recovered')
for label, (resistance, voltage, loss, energy) in (
    ('baseline', baseline), ('thinned only', thinned), ('thin and selective', selective)
):
    print(f'{label}: ASR={resistance * 1e4:.3f} ohm cm^2, voltage={voltage:.3f} V, hydrogen loss={loss:.3%}, energy={energy:.2f} kJ/mol delivered H2')

assert thinned[:2] == selective[:2]
assert thinned[0] < baseline[0] and thinned[1] < baseline[1]
assert selective[3] < baseline[3] < thinned[3]
print(f'Thinning only cuts the resistance score by {1 - thinned[0] / baseline[0]:.1%} but raises energy per delivered mole by {thinned[3] / baseline[3] - 1:.2%}')
print('Identical resistance and voltage scores conceal opposite changes in delivered-hydrogen energy versus baseline.')
