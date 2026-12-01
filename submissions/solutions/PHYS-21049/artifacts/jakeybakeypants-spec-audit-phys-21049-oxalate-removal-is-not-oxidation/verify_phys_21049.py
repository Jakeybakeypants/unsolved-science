from math import exp, isclose, log

# Synthetic Bayer-liquor example, not a fit to plant data.
# Concentrations are mmol/L; carbon inventories are mmol C/L.
# Both sinks are modeled as first order in oxalate above a reference floor.
# For precipitation the floor represents an illustrative saturation level.
# Oxidation: C2O4^2- + 0.5 O2 + 2 OH- -> 2 CO3^2- + H2O.
# Precipitation: C2O4^2- + 2 Na+ -> Na2C2O4(s).
initial = 10.0
floor = 2.0
rate = log(4.0) / 60.0
minutes = (0, 5, 15, 30, 60)


def simulate(oxidation_share):
    k_ox = oxidation_share * rate
    k_solid = (1.0 - oxidation_share) * rate
    k_total = k_ox + k_solid
    rows = []
    for t in minutes:
        dissolved = floor + (initial - floor) * exp(-k_total * t)
        lost = initial - dissolved
        oxidized = lost * k_ox / k_total
        precipitated = lost * k_solid / k_total
        filtered_toc = 2.0 * dissolved
        solid_organic_c = 2.0 * precipitated
        new_inorganic_c = 2.0 * oxidized
        oxygen_used = 0.5 * oxidized
        assert isclose(filtered_toc + solid_organic_c + new_inorganic_c, 2.0 * initial, abs_tol=1e-12)
        rows.append((filtered_toc, solid_organic_c, new_inorganic_c, oxygen_used))
    return rows


cases = [(share, simulate(share)) for share in (0.0, 0.5, 1.0)]
reference = cases[0][1]
max_gap = max(abs(row[0] - ref[0]) for _, rows in cases for row, ref in zip(rows, reference))
assert max_gap < 1e-12
assert isclose(reference[-1][0], 8.0)
assert isclose(cases[-1][1][-1][2] - reference[-1][2], 12.0)
assert isclose(cases[-1][1][-1][3] - reference[-1][3], 3.0)
print(f'Max filtered TOC difference across sampled times: {max_gap:.3g} mmol C/L')
print('At 60 min, every case has a 60% drop in filtered TOC: 20 to 8 mmol C/L.')
for share, rows in cases:
    toc, solids, inorganic, oxygen = rows[-1]
    mineralized_pct = 100.0 * inorganic / (2.0 * initial)
    print(f'Oxidation share of disappearance {share:.0%}: solid organic C = {solids:.1f}, new inorganic C = {inorganic:.1f} mmol C/L, O2 used = {oxygen:.1f} mmol/L, initial carbon mineralized = {mineralized_pct:.0f}%')
print('The full filtered TOC curve depends only on the sum of the two sink rates.')
