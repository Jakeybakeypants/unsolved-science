from fractions import Fraction as F


def joint_distribution(causal):
    table = {(d, y): F(0) for d in (0, 1) for y in (0, 1)}
    for u in (0, 1):
        for d in (0, 1):
            p_d = F(1, 2) if causal else (F(3, 4) if d == u else F(1, 4))
            for y in (0, 1):
                p_y = (F(3, 4) if y == d else F(1, 4)) if causal else F(int(y == u))
                table[d, y] += F(1, 2) * p_d * p_y
    return table


def intervention_mean(causal, d):
    return sum((F(1, 2) * (F(1 + 2 * d, 4) if causal else F(u)) for u in (0, 1)), F(0))


causal_table = joint_distribution(True)
confounded_table = joint_distribution(False)
total_variation = sum(abs(causal_table[cell] - confounded_table[cell]) for cell in causal_table) / 2
observed_gap = causal_table[1, 1] / (causal_table[1, 0] + causal_table[1, 1]) - causal_table[0, 1] / (causal_table[0, 0] + causal_table[0, 1])
causal_effect = intervention_mean(True, 1) - intervention_mean(True, 0)
confounded_effect = intervention_mean(False, 1) - intervention_mean(False, 0)
assert sum(causal_table.values()) == sum(confounded_table.values()) == 1
assert all(probability > 0 for probability in causal_table.values())
assert total_variation == 0 and observed_gap == causal_effect == F(1, 2) and confounded_effect == 0
print('Shared joint distribution for (exposure, outcome):', [(cell, str(probability)) for cell, probability in causal_table.items()])
print('Total variation distance between observed distributions:', total_variation)
print('Observed outcome gap in both models:', observed_gap)
print('Intervention effect with a causal relationship:', causal_effect)
print('Intervention effect with a common cause:', confounded_effect)
print('An independent observational replication has the same sampling law under either model at every sample size.')
