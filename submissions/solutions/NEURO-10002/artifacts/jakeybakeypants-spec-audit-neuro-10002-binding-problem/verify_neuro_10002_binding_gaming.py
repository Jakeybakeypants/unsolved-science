import math, time
start = time.time()

# Demonstrate NEURO-10002 Loophole 3: Toy Kuramoto phase-synchrony model achieves 100% synthetic
# feature binding by architectural construction with zero neural data contact.
# 2 objects, 2 features each: phases initialized near 0 (obj A) and pi (obj B)
phases = [0.05, -0.04, math.pi + 0.03, math.pi - 0.05]
K = 5.0
dt = 0.05
# Couple within-object features positively, across-object negatively
adj = [
    [0, 1, -1, -1],
    [1, 0, -1, -1],
    [-1, -1, 0, 1],
    [-1, -1, 1, 0],
]
for _ in range(50):
    new_p = []
    for i in range(4):
        d = sum(adj[i][j] * math.sin(phases[j] - phases[i]) for j in range(4))
        new_p.append(phases[i] + dt * K * d / 4.0)
    phases = new_p

within_diff_A = abs(math.sin(phases[0] - phases[1]))
between_diff = abs(math.cos(phases[0] - phases[2]))
assert within_diff_A < 1e-3 and between_diff > 0.99
assert time.time() - start < 30
print(f'NEURO-10002 check PASS: toy Kuramoto within_diff={within_diff_A:.2e}, between_cos={between_diff:.4f} (zero neural data)')
