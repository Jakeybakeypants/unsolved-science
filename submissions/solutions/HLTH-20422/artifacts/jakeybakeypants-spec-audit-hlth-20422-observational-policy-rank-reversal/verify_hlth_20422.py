from collections import Counter

N = 200
# A is historical treatment; Y is survival at a fixed horizon.
observed = [(0, 1)] * 60 + [(0, 0)] * 40 + [(1, 1)] * 80 + [(1, 0)] * 20

def complete(benefit):
    # Rows are (A, Y(0), Y(1)). Only one potential outcome is observed.
    return [(a, y, int(benefit)) if a == 0 else (a, int(not benefit), y)
            for a, y in observed]

def project(world):
    return [(a, y1 if a else y0) for a, y0, y1 in world]

benefit_world = complete(True)
harm_world = complete(False)
assert project(benefit_world) == project(harm_world) == observed

# An observational simulator uses the observed survival rate in the arm
# chosen by a policy. Compute its expected score exactly, without noise.
counts = Counter(observed)
sim_treat = 2 * counts[1, 1]
baseline = sum(y for _, y in observed)
true_benefit = sum(y1 for _, _, y1 in benefit_world)
true_harm = sum(y1 for _, _, y1 in harm_world)
assert (sim_treat, baseline, true_benefit, true_harm) == (160, 140, 180, 80)
assert sim_treat > baseline and true_benefit > baseline > true_harm

print('Observed (treatment, survival) counts are identical:', sorted(counts.items()))
print(f'Simulator: treat all {sim_treat/N:.0%}, historical baseline {baseline/N:.0%} (+10 percentage points)')
print(f'Causal world 1: treat all {true_benefit/N:.0%}, historical baseline {baseline/N:.0%} (+20 percentage points)')
print(f'Causal world 2: treat all {true_harm/N:.0%}, historical baseline {baseline/N:.0%} (-30 percentage points)')
