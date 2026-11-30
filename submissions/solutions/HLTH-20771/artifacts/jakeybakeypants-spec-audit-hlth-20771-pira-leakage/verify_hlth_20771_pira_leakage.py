import math, random, time
start = time.time()
random.seed(42)

# Demonstrate HLTH-20771 Loophole 1 & 2: EDSS label leakage without landmark t0
# Simulate 200 MS patients: true hazard depends on PRL/NfL, EDSS at t_event reflects PIRA label
n = 200
patients = []
for _ in range(n):
    nfl = random.gauss(0, 1)
    edss_t0 = random.uniform(1.0, 4.0)
    pira = 1 if (0.8 * nfl + random.gauss(0, 1.2)) > 0.5 else 0
    edss_event = edss_t0 + (1.0 if pira else 0.0) + random.gauss(0, 0.1)
    patients.append((edss_t0, edss_event, nfl, pira))

def auc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    wins = sum(1.0 if p > q else (0.5 if p == q else 0.0) for p in pos for q in neg)
    return wins / (len(pos) * len(neg))

y = [p[3] for p in patients]
# Leaked model uses (edss_event - edss_t0) without landmark enforcement
leaked_scores = [p[1] - p[0] for p in patients]
# Valid landmarked model uses only pre-t0 NfL + baseline EDSS
valid_scores = [0.8 * p[2] for p in patients]

auc_leaked = auc(leaked_scores, y)
auc_valid = auc(valid_scores, y)
assert auc_leaked > 0.99, f'Expected near-perfect leaked AUC, got {auc_leaked}'
assert auc_valid < 0.85, f'Expected realistic valid AUC, got {auc_valid}'
assert time.time() - start < 30
print(f'HLTH-20771 check PASS: leaked_AUC={auc_leaked:.4f} (exploits missing t0) vs landmarked_AUC={auc_valid:.4f}')
