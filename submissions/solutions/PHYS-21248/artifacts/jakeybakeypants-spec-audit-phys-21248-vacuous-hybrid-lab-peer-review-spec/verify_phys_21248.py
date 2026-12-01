import itertools

# PHYS-21248 audit: the verification block cannot distinguish contradictory claims,
# and its 'lab OR expert review' clause lets a tier3_hybrid_lab problem pass with no lab data.

# ---- Part 1: logic of the stated criteria ----
# criteria: 'reproducible in-silico / analytical screening followed by
#            experimental lab confirmation OR expert review'
# tier = tier3_hybrid_lab, adapter = protocol_peer_review, verifier_repo = pending

def criteria_pass(stage1_screen, lab_confirmation, expert_review):
    return stage1_screen and (lab_confirmation or expert_review)

print('stage1 lab expert -> pass')
lab_free = []
for s, l, e in itertools.product([False, True], repeat=3):
    p = criteria_pass(s, l, e)
    print(' ', int(s), '   ', int(l), '  ', int(e), '   ->', p)
    if p and not l:
        lab_free.append((s, l, e))
print('Passing combinations with NO experimental lab data:', len(lab_free))
assert len(lab_free) >= 1

# stage 1 is not defined: no observable, material, defect type, tolerance, or reference data.
# Any callable that returns True is a valid screening, so the in-silico stage is vacuous.
def arbitrary_screen(_claim):
    return True

# ---- Part 2: the topic (defects in 2D materials) has unfixed observables ----
# Same DFT total energies, two defensible conventions -> very different 'vacancy formation energy'.
# Example: neutral S vacancy in MoS2. Numbers are typical literature magnitudes.
dH_MoS2 = -2.9          # eV per formula unit, approximate formation enthalpy
E_f_S_rich = 2.70       # eV, S-rich limit (mu_S = mu_S_bulk)
# The chemical-potential window is dmu_S in [dH/2, 0], width 1.45 eV
dmu_low = dH_MoS2 / 2.0
E_raw = E_f_S_rich - 0.0                    # E_def - E_pris + mu_S_bulk at dmu_S = 0

def E_f(dmu_S):
    return E_raw + dmu_S

claim_A = E_f(0.0)         # S-rich convention
claim_B = E_f(dmu_low)     # Mo-rich convention
print('\nS-vacancy formation energy, identical total energies:')
print('  claim A (S-rich limit): %.2f eV' % claim_A)
print('  claim B (Mo-rich limit): %.2f eV' % claim_B)
print('  spread from unspecified chemical potential: %.2f eV' % (claim_A - claim_B))

# Finite-size error: E(L) = E_inf + a/L (charged or strain-field defects), a = 0.9 eV*cell units
a = 0.9
for L in (3, 4, 6, 12):
    print('  supercell %dx%d: E_f shift vs infinite cell = %.3f eV' % (L, L, a / L))

# Both contradictory claims pass the stated criteria because no reference convention or tolerance is defined.
for name, val in (('A', claim_A), ('B', claim_B)):
    ok = criteria_pass(arbitrary_screen(val), False, True)
    print('claim', name, 'accepted by criteria with expert_review only:', ok)
    assert ok

assert abs((claim_A - claim_B) - 1.45) < 1e-9
print('\nPROOF: contradictory claims (differing by 1.45 eV, over 50 percent) both satisfy the spec; no lab data required.')
