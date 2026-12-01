F = 96485.33212
SECONDS = 3600
CU_FEED_MOL = 0.10
H2_FEED_MOL = 0.05
O2_FEED_MOL = 0.02


def account(current, voltage, copper_charge_fraction, auxiliary_watts):
    electron_mol = current * SECONDS / F
    # H2 oxidation supplies two electrons per molecule. Copper deposition
    # consumes two electrons per ion; oxygen reduction consumes four per O2.
    hydrogen_used = electron_mol / 2
    copper_recovered = electron_mol * copper_charge_fraction / 2
    oxygen_used = electron_mol * (1 - copper_charge_fraction) / 4
    assert 0 <= hydrogen_used <= H2_FEED_MOL
    assert 0 <= copper_recovered <= CU_FEED_MOL
    assert 0 <= oxygen_used <= O2_FEED_MOL
    assert abs(2 * hydrogen_used - 2 * copper_recovered - 4 * oxygen_used) < 1e-12
    gross_wh = current * voltage * SECONDS / 3600
    net_wh = gross_wh - auxiliary_watts * SECONDS / 3600
    return gross_wh, net_wh, copper_recovered / CU_FEED_MOL


baseline = account(1.0, 0.45, 0.80, 0.05)
candidate = account(2.0, 0.40, 0.20, 0.70)
assert candidate[0] > baseline[0]
assert candidate[1] < baseline[1] and candidate[2] < baseline[2]
print('Deterministic balance counterexample to the written criterion; not a live adapter test.')
print('Both cases use identical inlet inventories and run time.')
print('Case       Gross Wh  Net Wh  Copper feed recovered')
for name, (gross, net, recovery) in [('Baseline', baseline), ('Candidate', candidate)]:
    print(f'{name:9}  {gross:8.3f}  {net:6.3f}  {recovery:21.2%}')
for label, before, after in zip(('Gross energy', 'Net energy', 'Copper recovery'), baseline, candidate):
    print(f'{label}: {after / before - 1:+.2%} relative to baseline')
print('Gross-only scoring accepts the candidate; net energy and copper recovery both rank it lower.')
