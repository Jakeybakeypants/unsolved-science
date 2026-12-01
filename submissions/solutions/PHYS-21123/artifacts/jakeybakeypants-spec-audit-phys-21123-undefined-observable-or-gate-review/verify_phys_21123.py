import math

RHO = 10490.0  # kg/m3, silver-like nano-object (illustrative)

def pmass_mg(d_nm):
    return RHO * math.pi / 6.0 * (d_nm * 1e-9) ** 3 * 1e6

def observables(total_mg_per_kg, mass_fracs):
    num = 0.0
    num_lt10 = 0.0
    for d, f in mass_fracs.items():
        n = total_mg_per_kg * f / pmass_mg(d)
        num += n
        if d < 10:
            num_lt10 += n
    return {'mass_mg_per_kg': total_mg_per_kg, 'number_per_kg': num, 'number_lt10nm_per_kg': num_lt10}

MASS_LIMIT = 0.01   # mg/kg (illustrative mass-based limit)
NUM_LIMIT = 1e10    # particles/kg (illustrative number-based limit)

def verdict_mass(o):
    return o['mass_mg_per_kg'] <= MASS_LIMIT

def verdict_number(o):
    return o['number_per_kg'] <= NUM_LIMIT

# Dataset X: mostly 100 nm by mass, with a trace of 5 nm material
X = observables(0.009, {5: 0.001, 100: 0.999})
# Dataset Y: only 100 nm particles, higher total mass
Y = observables(0.02, {100: 1.0})

print('Dataset X:', X)
print('Dataset Y:', Y)
print('X mass-pass:', verdict_mass(X), ' X number-pass:', verdict_number(X))
print('Y mass-pass:', verdict_mass(Y), ' Y number-pass:', verdict_number(Y))

# Same measured migration data, opposite verdicts depending on the unspecified observable.
assert verdict_mass(X) and not verdict_number(X)
assert (not verdict_mass(Y)) and verdict_number(Y)
# The two metrics also rank the datasets in opposite order.
assert X['mass_mg_per_kg'] < Y['mass_mg_per_kg']
assert X['number_per_kg'] > Y['number_per_kg']
print('RESULT: mass-based and number-based readings of the same migration data give opposite verdicts and opposite rankings.')

# Literal reading of the catalog criteria text
criteria = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
has_digit = any(c.isdigit() for c in criteria)
has_or_gate = ' or ' in criteria
print('criteria contains any numeric threshold:', has_digit, '| contains or-gate:', has_or_gate)
assert (not has_digit) and has_or_gate

def literal_verifier(stage1_claimed_pass, lab_data, expert_approval):
    return bool(stage1_claimed_pass and (lab_data or expert_approval))

# Tier says 'hybrid_lab' but a submission with no lab data and a self-declared stage 1 passes.
no_lab = literal_verifier(True, False, True)
print('passes with zero experimental data (expert review only):', no_lab)
assert no_lab is True
# And the verifier cannot reject anything else, because stage 1 has no defined observable or threshold.
assert literal_verifier(False, True, True) is False
print('Stage 1 is a free boolean: no observable, size cut-off, simulant, temperature, time, LOD or dissolution handling is defined.')
print('CONFIRMED: spec admits observable ambiguity and a lab-stage bypass.')
