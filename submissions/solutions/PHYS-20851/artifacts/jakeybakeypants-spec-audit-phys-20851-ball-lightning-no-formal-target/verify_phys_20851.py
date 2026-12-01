import math
import json

# PHYS-20851: tier1_formal / exact_numeric_verifier / 'zero approximation'
# Problem: 'Ball Lightning: An Unsolved Problem in Atmospheric Physics'.
# The statement is a catalog template with no formal proposition, no
# parameters, no observable and no acceptance predicate. Any verifier
# with 'zero approximation' semantics must compare a submitted payload
# to a defined target. We show that with no target defined, contradictory
# 'ball lightning models' all pass equally, so the check is vacuous.

spec = {
    'statement_has_formal_claim': False,
    'statement_has_target_value': False,
    'statement_has_units_or_observable': False,
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
}

# Natural, mutually incompatible candidate 'results' a submitter could post
# (energy density of a ball lightning, in J/cm^3; literature spans ~1e-2..1e3)
candidates = {
    'vaporized_silicon_model_J_per_cm3': 1.0e2,
    'microwave_cavity_model_J_per_cm3': 3.0e-1,
    'vortex_ring_plasma_model_J_per_cm3': 5.0e0,
    'trivial_zero': 0.0,
}

def exact_numeric_verifier(payload, target=None):
    # Faithful to the stated criterion: exact, zero approximation.
    # With target=None there is nothing to compare to; the only
    # self-consistency test available is an internal tautology.
    if target is None:
        return payload == payload  # always True for finite numbers
    return payload == target

results = {k: exact_numeric_verifier(v) for k, v in candidates.items()}
spread = max(candidates.values()) / 1.0e-2
print('spec flags:', json.dumps(spec))
for k, v in results.items():
    print(f'{k:40s} value={candidates[k]:<10g} accepted={v}')

all_pass = all(results.values())
print('all mutually contradictory submissions accepted:', all_pass)
print('dynamic range of accepted values (x): %.1e' % spread)

# Any concrete target makes at most one candidate pass: show the contrast.
for tgt in candidates.values():
    n = sum(exact_numeric_verifier(v, tgt) for v in candidates.values())
    assert n == 1
print('with a defined target exactly 1 candidate passes; without one, %d/%d pass' % (sum(results.values()), len(results)))
assert all_pass and not math.isnan(spread)
print('PROOF: tier1_formal/exact_numeric_verifier is vacuous for PHYS-20851 (no formal target).')
