def discharge_energy_wh(capacity_ah, curvature):
    # Synthetic full-cell terminal trace at constant C/5, from 4.2 V to 3.0 V.
    n = 1000
    volts = []
    for k in range(n + 1):
        x = k / n
        volts.append(4.2 - 1.2 * x + curvature * x * (1 - x))
    # E = integral of terminal voltage over discharged charge.
    return capacity_ah * (sum(volts[1:-1]) + (volts[0] + volts[-1]) / 2) / n


cells = {
    'A': (0.12, 0.60, 0.65, 5.00),
    'B': (0.10, 0.30, 0.70, 2.50),
}
scores = {}
for name, (capacity, curvature, cathode_g, cell_g) in cells.items():
    energy = discharge_energy_wh(capacity, curvature)
    scores[name] = (1000 * energy / cathode_g, 1000 * energy / cell_g)
    print(f'{name}: {energy:.6f} Wh; {scores[name][0]:.2f} Wh/kg cathode active material; {scores[name][1]:.2f} Wh/kg complete cell')

active_a, cell_a = scores['A']
active_b, cell_b = scores['B']
active_gain = active_a / active_b - 1
cell_gain = cell_a / cell_b - 1
assert active_gain > 0.30 and cell_gain < -0.39
print(f'A versus B: {active_gain:+.2%} on cathode-active mass, {cell_gain:+.2%} on complete-cell mass')
print('Ranking reverses using the same terminal traces and measured-mass inputs. This tests specification ambiguity, not adapter acceptance.')
