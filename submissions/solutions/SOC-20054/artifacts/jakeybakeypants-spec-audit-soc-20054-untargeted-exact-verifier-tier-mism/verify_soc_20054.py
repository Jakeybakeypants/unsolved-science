from fractions import Fraction as F

# Literal model of the published criteria: 'exact algebraic/numeric verification with zero approximation'.
# The spec defines no target quantity, no input schema and no reference answer,
# so the only checkable content is exact equality of two rationals chosen by the submitter.
def verifier(claim):
    return claim['lhs'] == claim['rhs']

print('== 1. Content-free claims pass the exact verifier ==')
trivial = [
    {'name': 'one-half plus one-third equals five-sixths', 'lhs': F(1, 2) + F(1, 3), 'rhs': F(5, 6)},
    {'name': 'seven times three equals 21 (nothing to do with blood safety)', 'lhs': F(7) * F(3), 'rhs': F(21)},
]
for c in trivial:
    print('  accepted =', verifier(c), '|', c['name'])
    assert verifier(c)

print('== 2. Contradictory domain claims both pass (no identifiability) ==')
# Standard incidence x window-period residual-risk model for transfusion-transmitted virus.
# The source topic (virus safety of blood products) is an empirical estimate with uncertain inputs;
# the spec fixes none of them (incidence, window days, virus, assay, year, product).
def residual_risk(incidence_per_person_year, window_days):
    return incidence_per_person_year * F(window_days, 365)

paramsets = {
    'A (serology-era window, high incidence)': (F(1, 20000), 22),
    'B (NAT-era window, low incidence)': (F(1, 1000000), 5),
    'C (NAT, mid incidence)': (F(1, 200000), 8),
}
vals = {}
for name, (inc, win) in paramsets.items():
    r = residual_risk(inc, win)
    vals[name] = r
    # submitter declares its own computed value as the 'answer' -> exact equality trivially holds
    ok = verifier({'lhs': r, 'rhs': residual_risk(inc, win)})
    print('  %-45s risk/unit = %s (~%.3e)  accepted=%s' % (name, r, float(r), ok))
    assert ok

lo = min(vals.values())
hi = max(vals.values())
ratio = hi / lo
print('  max/min of mutually contradictory accepted answers = %.1fx' % float(ratio))
assert ratio > 100

print('== 3. Metadata mismatch ==')
spec = {
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'field': 'Business & Management',
    'title_topic': 'virus safety of blood/plasma products (transfusion medicine, epidemiology, 2000 review)',
    'verifier_repo': 'verifiers/pending/soc-20054',
}
print('  ', spec)
print('  tier1_formal promises Lean/Coq or exact arithmetic, but the source is an empirical state-of-knowledge review;')
print('  no theorem, identity or exact quantity exists to verify, and the verifier is still pending.')
print('RESULT: any self-referential exact identity is accepted and contradictory answers are indistinguishable.')
