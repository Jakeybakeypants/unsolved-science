import random, time
start = time.time()
random.seed(7)

# Demonstrate HLTH-20772 Loophole 4: Prognostic model ignoring therapy argument passes spec
# Simulate 100 subjects across 2 therapies (CIMT vs bimanual) and 2 CST patterns (ipsi vs contra)
# True response has strong CST_pattern x therapy interaction
records = []
for _ in range(100):
    sev = random.uniform(1, 5)
    cst = random.choice(['ipsi', 'contra'])
    therapy = random.choice(['CIMT', 'bimanual'])
    true_delta = 10.0 - 1.5 * sev + (6.0 if (cst == 'contra' and therapy == 'CIMT') else 0.0) + (6.0 if (cst == 'ipsi' and therapy == 'bimanual') else 0.0)
    records.append((sev, cst, therapy, true_delta))

# Therapy-blind model: f(sev, cst) ignores therapy completely!
def therapy_blind_pred(sev, cst, therapy):
    return 10.0 - 1.5 * sev + 3.0

# Difference between therapies is identically 0.0 for all patients
max_therapy_diff = max(abs(therapy_blind_pred(s, c, 'CIMT') - therapy_blind_pred(s, c, 'bimanual')) for s, c, _, _ in records)
rmse_blind = (sum((therapy_blind_pred(s, c, t) - y)**2 for s, c, t, y in records) / len(records)) ** 0.5
assert max_therapy_diff == 0.0
assert time.time() - start < 30
print(f'HLTH-20772 check PASS: therapy-blind model has max_therapy_diff={max_therapy_diff:.1f}, RMSE={rmse_blind:.2f}')
