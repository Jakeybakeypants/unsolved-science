from random import Random

ATTEMPTS = 1000
SEED = 21386


def simulate(qualified_count, phase_impacts):
    # Each batch is one independent module lifetime with a full inventory.
    # A qualifying result meets the same acceptance rule for either system.
    trace = [True] * qualified_count + [False] * (ATTEMPTS - qualified_count)
    Random(SEED).shuffle(trace)
    return sum(phase_impacts), len(trace), sum(trace)


# Synthetic kg CO2e for provisioning, operation, and retirement.
baseline = simulate(900, (20, 60, 10))
candidate = simulate(300, (15, 25, 5))
b, ba, bq = baseline
c, ca, cq = candidate
per_attempt_ratio = (c * ba) / (b * ca)
per_qualified_ratio = (c * bq) / (b * cq)
assert ba == ca and bq == 3 * cq
assert c * ba < b * ca
assert c * bq > b * cq
assert simulate(300, (15, 25, 5)) == candidate
for name, (impact, attempts, qualified) in [('Baseline', baseline), ('Candidate', candidate)]:
    print(f'{name}: {impact} kg CO2e, {attempts} attempts, {qualified} qualifying results')
    print(f'  {impact / attempts:.3f} kg CO2e per attempt; {impact / qualified:.3f} per qualifying result')
print(f'Candidate change per attempt: {100 * (per_attempt_ratio - 1):+.1f}%')
print(f'Candidate change per qualifying result: {100 * (per_qualified_ratio - 1):+.1f}%')
print(f'Matched service of {bq} qualifying results: baseline {b} kg CO2e; candidate {3 * c} kg CO2e using three independent module lifetimes')
print('Rank reversal: same inventory and fixed-seed traces, different service denominator.')
