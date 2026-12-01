from fractions import Fraction

N = 1000
TAKEOVERS = 100
LIMIT = Fraction(1, 100)


def world(hidden_failures):
    # Each row records a scenario, a takeover flag, and final safe completion.
    # Takeover occurs before the robot would act, and the supervisor completes safely.
    # The separate variable records what the robot would do without takeover.
    rows = []
    autonomous_failures = 0
    for scenario in range(N):
        takeover = scenario < TAKEOVERS
        would_fail = scenario < hidden_failures
        final_safe = takeover or not would_fail
        rows.append((scenario, takeover, final_safe))
        autonomous_failures += int(would_fail)
    return tuple(rows), Fraction(autonomous_failures, N)


reference, low_risk = world(0)
other_log, high_risk = world(TAKEOVERS)
assert reference == other_log
completion = Fraction(sum(row[2] for row in reference), N)
takeover_rate = Fraction(sum(row[1] for row in reference), N)
assert completion == 1
assert takeover_rate == Fraction(1, 10)
compatible_risks = set()
for hidden_failures in range(TAKEOVERS + 1):
    log, risk = world(hidden_failures)
    assert log == reference
    compatible_risks.add(risk)
assert len(compatible_risks) == 101
assert low_risk < LIMIT < high_risk
print(f'Exactly identical observed logs: {len(reference)} scenarios')
print(f'Observed safe completion: {completion}; takeover rate: {takeover_rate}')
print(f'Autonomous failure with no takeover: {low_risk} versus {high_risk}')
print(f'Illustrative {LIMIT} failure cap: first world passes, second fails')
print(f'Sharp finite-suite bounds: {min(compatible_risks)} to {max(compatible_risks)} ({len(compatible_risks)} possible rates)')
