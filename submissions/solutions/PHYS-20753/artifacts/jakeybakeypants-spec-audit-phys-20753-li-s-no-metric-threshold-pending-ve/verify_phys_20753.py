import math

S_CAP = 1675.0   # mAh/g sulfur, theoretical
LI_CAP = 3862.0  # mAh/g lithium
V = 2.1          # average cell voltage

def cell(load_mg, es_ml_g, s_frac=0.70, li_excess=3.0, util=0.60, inert_mg=15.0):
    # per cm2 of electrode
    s_g = load_mg / 1000.0
    cap_mah = s_g * S_CAP * util
    energy_mwh = cap_mah * V
    cathode_mg = load_mg / s_frac
    elyte_mg = es_ml_g * load_mg * 1.2  # uL -> mg at 1.2 g/mL
    li_mg = (s_g * S_CAP / LI_CAP) * li_excess * 1000.0
    total_mg = cathode_mg + elyte_mg + li_mg + inert_mg
    return cap_mah, energy_mwh, energy_mwh / total_mg * 1000.0  # Wh/kg

print('Same nominal claim: sulfur loading > 10 mg/cm2')
rows = []
for name, load, es, ex in [
    ('lean   E/S=3,  Li 2x ', 10.1, 3.0, 2.0),
    ('flooded E/S=15, Li 6x', 10.1, 15.0, 6.0),
]:
    cap, e, wh = cell(load, es, li_excess=ex)
    rows.append(wh)
    print(f'{name}: load={load} mg/cm2 areal_cap={cap:.2f} mAh/cm2 cell_energy={wh:.1f} Wh/kg')
print(f'Cell-level Wh/kg ratio between two cells that both satisfy >10 mg/cm2: {rows[0]/rows[1]:.2f}x')
assert rows[0] / rows[1] > 2.0

# Threshold sensitivity: tiny loading difference flips pass/fail, no tolerance/definition given
for load in (9.99, 10.01):
    print(f'load={load} -> passes >10? {load > 10}')

# Loading definition ambiguity: sulfur-only vs total cathode loading
sulfur = 7.5
total_cathode = sulfur / 0.70
print(f'sulfur={sulfur} mg/cm2 but total cathode={total_cathode:.2f} mg/cm2 -> same cell passes or fails depending on definition')
assert sulfur < 10 < total_cathode

# Verifier gap: no numeric criteria exist in the spec
criteria = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
nums = [t for t in criteria.replace('/', ' ').split() if any(c.isdigit() for c in t)]
print('numeric thresholds in verification.criteria:', nums)
assert nums == []
print('PROOF: acceptance is unconstrained; E/S ratio, N/P ratio, cycle life, rate, loading definition all unspecified.')
