from fractions import Fraction

# Synthetic records for a binary adverse crop outcome at a fixed follow-up.
n = 1000
observed = 800
control_events = 240
intervention_events = 120
missing = n - observed

observed_rr = Fraction(intervention_events, control_events)
print(f'Observed adverse outcome: control {control_events}/{observed}, intervention {intervention_events}/{observed}')
print(f'Follow-up: {observed / n:.0%} in both arms; complete-case risk ratio: {float(observed_rr):.2f}')

# Enumerate all event counts among units with missing outcomes in each arm.
differences = {
    intervention_events + i - control_events - c
    for i in range(missing + 1)
    for c in range(missing + 1)
}
lo, hi = min(differences), max(differences)
assert observed_rr == Fraction(1, 2)
assert (lo, hi) == (-320, 80)
assert 0 in differences
print(f'Sharp full-cohort risk-difference bounds: {100 * lo / n:+.1f} to {100 * hi / n:+.1f} percentage points')
print(f'Benefit completion: control {(control_events + missing) / n:.0%}, intervention {intervention_events / n:.0%}')
print(f'Harm completion: control {control_events / n:.0%}, intervention {(intervention_events + missing) / n:.0%}')
print('Both completions preserve every observed count; reproducing those counts cannot establish the sign of the effect.')
