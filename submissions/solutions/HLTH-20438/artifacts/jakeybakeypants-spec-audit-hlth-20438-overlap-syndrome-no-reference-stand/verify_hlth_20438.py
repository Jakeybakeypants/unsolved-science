import math


def cells(pi, se_a, sp_a, se_b, sp_b):
    # joint distribution of two conditionally independent binary criteria sets (A, B)
    a1 = (se_a, 1 - sp_a)
    b1 = (se_b, 1 - sp_b)
    p11 = pi * a1[0] * b1[0] + (1 - pi) * a1[1] * b1[1]
    p10 = pi * a1[0] * (1 - b1[0]) + (1 - pi) * a1[1] * (1 - b1[1])
    p01 = pi * (1 - a1[0]) * b1[0] + (1 - pi) * (1 - a1[1]) * b1[1]
    p00 = 1.0 - p11 - p10 - p01
    return (p11, p10, p01, p00)


# Ground-truth scenario: true overlap-syndrome prevalence 5 percent among AIH/PBC referrals,
# two diagnostic criteria sets (e.g. Paris criteria = A, simplified IAIHG score = B).
PI, SE_A, SP_A, SE_B, SP_B = 0.05, 0.90, 0.95, 0.80, 0.90
target = cells(PI, SE_A, SP_A, SE_B, SP_B)
p_a = PI * SE_A + (1 - PI) * (1 - SP_A)
p_b = PI * SE_B + (1 - PI) * (1 - SP_B)
p11 = target[0]
cov = p11 - p_a * p_b

print('HLTH-20438 spec audit: no reference standard => accuracy / prevalence unidentifiable')
print('True scenario: prev=%.3f SeA=%.2f SpA=%.2f SeB=%.2f SpB=%.2f' % (PI, SE_A, SP_A, SE_B, SP_B))
print('Observable 2x2 agreement table: ' + ', '.join('%.6f' % x for x in target))

# Closed-form family of alternative parameter sets with IDENTICAL observable table:
# pick prevalence pi2 and SeA2; then SpA2, SeB2, SpB2 are determined by
#   (SeA2 - pA)(SeB2 - pB) = cov (1 - pi2) / pi2
valid = []
for i in range(1, 600):
    pi2 = i / 1000.0
    for j in range(1, 200):
        se_a2 = j / 200.0
        if se_a2 <= p_a + 1e-9:
            continue
        se_b2 = p_b + cov * (1 - pi2) / (pi2 * (se_a2 - p_a))
        if not (0.0 <= se_b2 <= 1.0):
            continue
        sp_a2 = 1 - (p_a - pi2 * se_a2) / (1 - pi2)
        sp_b2 = 1 - (p_b - pi2 * se_b2) / (1 - pi2)
        if not (0.0 <= sp_a2 <= 1.0 and 0.0 <= sp_b2 <= 1.0):
            continue
        # both criteria better than chance
        if se_a2 + sp_a2 - 1 <= 0 or se_b2 + sp_b2 - 1 <= 0:
            continue
        c2 = cells(pi2, se_a2, sp_a2, se_b2, sp_b2)
        err = max(abs(x - y) for x, y in zip(c2, target))
        if err < 1e-12:
            valid.append((pi2, se_a2, sp_a2, se_b2, sp_b2, err))

print('Number of distinct parameter sets reproducing the table to <1e-12: %d' % len(valid))
assert len(valid) > 100
lo = min(valid, key=lambda t: t[0])
hi = max(valid, key=lambda t: t[0])
for name, t in (('lowest-prevalence', lo), ('highest-prevalence', hi)):
    print('%s alt: prev=%.3f SeA=%.3f SpA=%.3f SeB=%.3f SpB=%.3f (max cell err %.1e)' % ((name,) + t))
print('Prevalence consistent with identical data ranges %.3f to %.3f' % (lo[0], hi[0]))
assert hi[0] - lo[0] > 0.03
se_a_vals = [t[1] for t in valid]
sp_a_vals = [t[2] for t in valid]
print('Criteria-A sensitivity range among equivalent models: %.3f to %.3f' % (min(se_a_vals), max(se_a_vals)))
print('Criteria-A specificity range among equivalent models: %.3f to %.3f' % (min(sp_a_vals), max(sp_a_vals)))
assert max(se_a_vals) - min(se_a_vals) > 0.2

# Metric-gaming: a degenerate 'always no overlap syndrome' rule scores high raw accuracy.
acc_trivial = 1 - PI
print('Trivial always-negative classifier accuracy at prevalence %.2f: %.3f (sensitivity 0)' % (PI, acc_trivial))
assert acc_trivial >= 0.95

print('CONCLUSION: the criteria give no gold standard, metric, threshold or dataset; sensitivity,')
print('specificity and prevalence claimed for any overlap-syndrome criteria are unfalsifiable from')
print('observable data, and the verifier (protocol_peer_review, repo pending) cannot adjudicate them.')
