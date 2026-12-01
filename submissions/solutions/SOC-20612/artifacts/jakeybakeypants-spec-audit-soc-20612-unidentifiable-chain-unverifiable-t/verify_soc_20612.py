import math
import random

# Stdlib only (no numpy needed).

def chain_cov(beta, noise):
    # Linear-Gaussian chain v0 -> v1 -> ... ; v_k = beta[k-1]*v_{k-1} + e_k, Var(e_k)=noise[k]
    n = len(noise)
    var = [noise[0]]
    for k in range(1, n):
        var.append(beta[k - 1] ** 2 * var[-1] + noise[k])
    S = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            p = 1.0
            for k in range(i, j):
                p *= beta[k]
            S[i][j] = S[j][i] = var[i] * p
    return S

def maxdiff(A, B):
    return max(abs(A[i][j] - B[i][j]) for i in range(len(A)) for j in range(len(A)))

print('=== PART A: causal direction of the continuum is not identifiable ===')
# Forward chain: aptitude(X) -> ability(A) -> prof.important quality(P) -> competence(C)
beta_f = [0.8, 0.5, 0.6]
noise_f = [1.0, 0.36, 0.75, 0.64]
S = chain_cov(beta_f, noise_f)
# Reverse chain: competence -> PIQ -> ability -> aptitude, fitted to the SAME covariance
order = [3, 2, 1, 0]
var_r = [S[order[0]][order[0]]]
beta_r, noise_r = [], [S[3][3]]
for k in range(1, 4):
    i, j = order[k], order[k - 1]
    b = S[i][j] / S[j][j]
    beta_r.append(b)
    noise_r.append(S[i][i] - b * b * S[j][j])
Sr = chain_cov(beta_r, noise_r)
S_back = [[Sr[3 - i][3 - j] for j in range(4)] for i in range(4)]
d = maxdiff(S, S_back)
print('forward  betas (X->A->P->C):', beta_f)
print('reverse  betas (C->P->A->X):', [round(x, 4) for x in beta_r])
print('max |Sigma_forward - Sigma_reverse| over all 4 measured constructs = %.3e' % d)
assert d < 1e-12
print('=> opposite causal orderings reproduce ALL observable moments exactly.')

print()
print('=== PART B: mediator parameters unidentifiable when only aptitude & competence are observed ===')
def xc_moments(a, b, c, s1, s2, s3):
    M = chain_cov([a, b, c], [1.0, s1, s2, s3])
    return M[0][3], M[3][3], M
# Model 1
a1, b1, c1, s11, s21, s31 = 0.8, 0.5, 0.6, 0.36, 0.75, 0.64
cov1, varC1, M1 = xc_moments(a1, b1, c1, s11, s21, s31)
# Model 2: very different ability/PIQ loadings, same product a*b*c, noise tuned to match Var(C)
a2, b2, c2, s12, s22 = 0.4, 1.5, 0.4, 0.84, 0.1
varP2 = b2 ** 2 * (a2 ** 2 + s12) + s22
s32 = varC1 - c2 ** 2 * varP2
assert s32 > 0
cov2, varC2, M2 = xc_moments(a2, b2, c2, s12, s22, s32)
print('Model1 a,b,c =', (a1, b1, c1), ' Cov(X,C)=%.6f Var(C)=%.6f' % (cov1, varC1))
print('Model2 a,b,c =', (a2, b2, c2), ' Cov(X,C)=%.6f Var(C)=%.6f' % (cov2, varC2))
print('Cov(X,A) differs: %.3f vs %.3f ; Cov(A,C) differs: %.3f vs %.3f' % (M1[0][1], M2[0][1], M1[1][3], M2[1][3]))
assert abs(cov1 - cov2) < 1e-12 and abs(varC1 - varC2) < 1e-12
print('=> identical observable (X,C) data, materially different claims about the ability/PIQ stages.')

print()
print('=== PART C: fixed-seed overfitting of an unconstrained in-silico screening stage ===')
def trial(seed, n=50):
    rng = random.Random(seed)
    x = [rng.gauss(0, 1) for _ in range(n)]
    y = [rng.gauss(0, 1) for _ in range(n)]  # pure noise: NO relation by construction
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    r = sxy / math.sqrt(sxx * syy)
    z = math.atanh(r) * math.sqrt(n - 3)
    return r, math.erfc(abs(z) / math.sqrt(2))
found = None
for s in range(2000):
    r, p = trial(s)
    if p < 0.001:
        found = (s, r, p)
        break
print('first null-data seed giving a "significant" aptitude->competence link: seed=%s r=%.3f p=%.5f' % found)
r2, p2 = trial(found[0])
assert p2 == found[2]
print('re-running that seed reproduces it bit-for-bit ("reproducible" screening) on pure noise.')
hits = sum(1 for s in range(400) if trial(s)[1] < 0.05)
print('null seeds with p<0.05 out of 400: %d (expected ~20) -> seed choice is a free gaming knob' % hits)

print()
print('=== PART D: tier/adapter/criteria mismatch (machine-checkable conditions) ===')
spec = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20612',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2020, 17 citations) in Psychology > Organizational & Industrial Psychology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}
pending = 'pending' in spec['verifier_repo']
has_or = ' or expert review' in spec['criteria']
numbers = [t for t in spec['criteria'].replace(',', ' ').split() if any(ch.isdigit() for ch in t)]
print('verifier is placeholder (pending):', pending)
print('lab confirmation replaceable by "expert review" via OR:', has_or)
print('numeric thresholds/effect sizes/sample sizes in criteria:', len(numbers))
print('named construct, measurement instrument, or concrete question in statement:', any(w in spec['statement'].lower() for w in ('aptitude', 'competence', 'ability', 'qualities')))
# Boolean structure of acceptance: stage1 AND (lab OR expert).  Stage1 can be satisfied by Part C; expert review is
# an unconstrained human judgement, so the lab branch (the 'hybrid_lab' part of the tier) is never required.
def accept(stage1, lab, expert):
    return stage1 and (lab or expert)
print('accept(stage1=True via cherry-picked seed, lab=False, expert=True) =', accept(True, False, True))
assert pending and has_or and len(numbers) == 0
print('\nALL CHECKS PASSED: spec is non-identifiable, gameable, and has no real verifier.')
