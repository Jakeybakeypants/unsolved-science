import math
import random

# Self-contained, stdlib only (no numpy/scipy needed).

SPEC = {
    'id': 'SOC-20457',
    'domain': 'Social Sciences',
    'subfield': 'Organizational Behavior & Human Resources',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20457',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== Part 0: structural mismatch checks on the spec text ===')
has_digit = any(ch.isdigit() for ch in SPEC['criteria'])
print('criteria contains any numeric threshold/metric:', has_digit)
print('tier demands lab stage but domain is:', SPEC['domain'], '/', SPEC['subfield'])
print('criteria uses OR between lab confirmation and expert review:', ' or ' in SPEC['criteria'])
print('verifier is still pending:', 'pending' in SPEC['verifier_repo'])
assert not has_digit

print()
print('=== Part 1: stage-1 reproducibility is satisfied by pure noise ===')
CHALLENGES = ['funding', 'mentorship', 'language', 'credentialing',
              'publication', 'interdisciplinary_norms', 'time', 'policy_access']

def fake_screen(seed):
    # A content-free 'analytical screen': ranks challenges by seeded random scores.
    r = random.Random(seed)
    scores = [r.random() for _ in CHALLENGES]
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    rank = [0] * len(scores)
    for pos, idx in enumerate(order):
        rank[idx] = pos + 1
    return rank

def spearman(a, b):
    n = len(a)
    d2 = sum((x - y) ** 2 for x, y in zip(a, b))
    return 1 - 6 * d2 / (n * (n * n - 1))

reproducible = all(fake_screen(s) == fake_screen(s) for s in range(50))
print('every seeded noise screen is bit-for-bit reproducible:', reproducible)

rhos = []
for s in range(300):
    rhos.append(spearman(fake_screen(s), fake_screen(s + 1000)))
mean_rho = sum(rhos) / len(rhos)
frac_agree = sum(1 for x in rhos if x > 0.5) / len(rhos)
print('mean Spearman between different-seed noise screens: %.3f' % mean_rho)
print('fraction of pairs with rho>0.5: %.3f' % frac_agree)
print('=> each noise run is a valid reproducible screen, yet they contradict one another;')
print('   the criteria name no data, observable, null model or effect size.')
assert reproducible and abs(mean_rho) < 0.1 and frac_agree < 0.2

print()
print('=== Part 2: expert-review acceptance depends on an unspecified quorum rule ===')

def accept_prob(k, p, need):
    return sum(math.comb(k, j) * p ** j * (1 - p) ** (k - j) for j in range(need, k + 1))

k = 5
for label, p in (('weak submission (p_accept=0.3)', 0.3),
                 ('coin-flip submission (p=0.5)', 0.5),
                 ('good submission (p=0.8)', 0.8)):
    any_one = accept_prob(k, p, 1)
    majority = accept_prob(k, p, k // 2 + 1)
    unanimous = accept_prob(k, p, k)
    print('%-32s any=%.4f majority=%.4f unanimous=%.4f' % (label, any_one, majority, unanimous))

weak_any = accept_prob(k, 0.3, 1)
weak_all = accept_prob(k, 0.3, k)
print('weak submission: pass probability ranges %.4f to %.4f depending on unstated rule (ratio %.0fx)'
      % (weak_all, weak_any, weak_any / weak_all))
assert weak_any > 0.8 and weak_all < 0.01

print()
print('=== Part 3: reviewer shopping when panel size is unspecified ===')
# A submitter may keep requesting reviewers until one accepts (no panel size / independence rule).
p = 0.1
for n in (1, 5, 20, 50):
    print('panel/shop size %2d, per-reviewer accept 0.10 -> P(at least one accept)=%.4f' % (n, 1 - (1 - p) ** n))
assert 1 - (1 - p) ** 50 > 0.99

print()
print('RESULT: spec admits noise-only stage-1 passes, a lab stage that is optional/inapplicable,')
print('and expert-review outcomes that can be steered by unstated quorum/panel rules.')
