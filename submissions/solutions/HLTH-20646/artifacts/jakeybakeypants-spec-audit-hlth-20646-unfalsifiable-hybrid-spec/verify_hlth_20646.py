import math

# ---------------------------------------------------------------
# Part A: the verification block, taken literally, accepts anything
# ---------------------------------------------------------------
SPEC = {
    'statement': 'Peer-reviewed open frontier (2022, 3 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20646',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

def has_number(s):
    return any(ch.isdigit() for ch in s)

crit = SPEC['criteria']
print('Criteria contain any numeric threshold/tolerance/endpoint:', has_number(crit))
print('Statement names a concrete observable/endpoint (WSS, patency, viscosity, ...):',
      any(k in SPEC['statement'].lower() for k in ['shear', 'patency', 'viscos', 'stenosis', 'flow', 'hematocrit']))
print('Verifier repo is pending placeholder:', 'pending' in SPEC['verifier_repo'])

def literal_verifier(payload):
    # The only machine-checkable content of the stated criteria:
    # stage 1 = some in-silico/analytical screen is declared reproducible,
    # stage 2 = some lab confirmation OR expert review is declared.
    # No target quantity, tolerance, dataset, or model is specified.
    stage1 = bool(payload.get('in_silico_screen_reproducible'))
    stage2 = bool(payload.get('lab_confirmation') or payload.get('expert_review'))
    return stage1 and stage2

submissions = {
    'empty-content claim': {'in_silico_screen_reproducible': True, 'expert_review': True},
    'contradictory claim A (anastomosis lowers WSS)': {'in_silico_screen_reproducible': True, 'lab_confirmation': True, 'claim': 'WSS decreases'},
    'contradictory claim B (anastomosis raises WSS)': {'in_silico_screen_reproducible': True, 'lab_confirmation': True, 'claim': 'WSS increases'},
}
for k, v in submissions.items():
    print('  literal verifier accepts', k, '->', literal_verifier(v))

# ---------------------------------------------------------------
# Part B: the unspecified rheology makes the same anastomosis 'pass' or 'fail'
# ---------------------------------------------------------------
def pries_rel_visc(D_um, H=0.45):
    D = D_um
    e45 = 220.0 * math.exp(-1.3 * D) + 3.2 - 2.44 * math.exp(-0.06 * D ** 0.645)
    g = 1.0 / (1.0 + 1e-11 * D ** 12)
    C = (0.8 + math.exp(-0.075 * D)) * (-1.0 + g) + g
    return 1.0 + (e45 - 1.0) * ((1 - H) ** C - 1) / ((1 - 0.45) ** C - 1)

def casson_app_visc(gamma, tau_y=0.005, mu_c=3.3e-3):
    return (math.sqrt(tau_y / gamma) + math.sqrt(mu_c)) ** 2

mu_plasma = 1.2e-3
R = 1.5e-3                       # graft/anastomosis radius (m)
Q = 20e-6 / 60.0                 # 20 mL/min in m^3/s
gamma = 4 * Q / (math.pi * R ** 3)   # Poiseuille wall shear rate

models = {
    'Newtonian plasma-only (1.2 mPa s)': mu_plasma,
    'Newtonian whole blood (3.5 mPa s)': 3.5e-3,
    'Pries 1994 in-vitro, Hct 0.30': mu_plasma * pries_rel_visc(2 * R * 1e6, 0.30),
    'Pries 1994 in-vitro, Hct 0.45': mu_plasma * pries_rel_visc(2 * R * 1e6, 0.45),
    'Pries 1994 in-vitro, Hct 0.55': mu_plasma * pries_rel_visc(2 * R * 1e6, 0.55),
    'Casson (tau_y=5 mPa, mu_c=3.3 mPa s)': casson_app_visc(gamma),
}
THRESH = 0.4  # Pa, commonly cited 'low WSS' atheroprone/intimal hyperplasia threshold
print('\nSame geometry (R=1.5 mm), same flow (20 mL/min), wall shear rate = %.1f 1/s' % gamma)
wss = {}
for name, mu in models.items():
    wss[name] = mu * gamma
    print('  %-40s mu=%.2f mPa s  WSS=%.3f Pa  low-WSS(<%.1f Pa)=%s' % (name, mu * 1e3, wss[name], THRESH, wss[name] < THRESH))
vals = list(wss.values())
print('WSS spread across equally defensible model choices: x%.2f' % (max(vals) / min(vals)))
flag_set = {v < THRESH for v in vals}
print('Binary low-WSS classification flips with model choice:', len(flag_set) == 2)
assert len(flag_set) == 2 and max(vals) / min(vals) > 2.5
print('\nCONCLUSION: criteria are unfalsifiable/non-binding and the hemodynamic observable is unidentifiable without a fixed rheology model, hematocrit and target endpoint.')
