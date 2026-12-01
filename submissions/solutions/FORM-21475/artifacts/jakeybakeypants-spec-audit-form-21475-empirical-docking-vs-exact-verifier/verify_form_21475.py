import random
import math

# Stdlib-only demo (no numpy needed).
# FORM-21475: 'Optimal affinity ranking for automated virtual screening validated in
# prospective D3R grand challenges' is paired with tier1_formal / exact_numeric_verifier
# ('zero approximation').  The underlying task is empirical: rank ligands by binding
# affinity measured with experimental noise, validated PROSPECTIVELY on unseen ligands.
# We show (a) an exact verifier on a public set is passed perfectly by a memorising
# lookup table with zero predictive value, (b) the physically optimal ranking FAILS the
# exact check because of measurement noise, (c) prospective performance is anti-correlated
# with passing the exact check.

def kendall_counts(a, b):
    n = len(a)
    conc = disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            s = (a[i] - a[j]) * (b[i] - b[j])
            if s > 0:
                conc += 1
            elif s < 0:
                disc += 1
    return conc, disc

def tau_a(a, b):
    n = len(a)
    c, d = kendall_counts(a, b)
    return (c - d) / (n * (n - 1) / 2)

def exact_verifier(pred, labels):
    # Models 'exact numeric verification with zero approximation':
    # accept iff the submitted ranking reproduces the label ranking with no discordant pair.
    c, d = kendall_counts(pred, labels)
    n = len(labels)
    return d == 0 and c == n * (n - 1) // 2

NF = 5
W = [1.2, -0.8, 0.9, 0.5, -0.6]
SIGMA_EXP = 1.0   # experimental noise (pK-like units, order of real assay error)
SIGMA_MODEL = 1.0 # error of an imperfect physics-based scorer

def make_set(rng, n):
    feats = [[rng.gauss(0, 1) for _ in range(NF)] for _ in range(n)]
    true = [sum(w * x for w, x in zip(W, f)) for f in feats]
    meas = [t + rng.gauss(0, SIGMA_EXP) for t in true]
    return feats, true, meas

rng = random.Random(21475)
N = 60

# Public set with released labels
pf, ptrue, pmeas = make_set(rng, N)

# Submission A: memorising lookup table of the public labels
lookup_pub = list(pmeas)
# Submission B: physically 'optimal' ranking = true latent affinity
opt_pub = list(ptrue)
# Submission C: realistic imperfect scorer
real_pub = [t + rng.gauss(0, SIGMA_MODEL) for t in ptrue]

print('=== Exact verifier on public set (n=%d) ===' % N)
for name, p in [('lookup/memorised', lookup_pub), ('true-affinity optimum', opt_pub), ('imperfect scorer', real_pub)]:
    print('%-24s tau=%.4f  exact_verifier_accepts=%s' % (name, tau_a(p, pmeas), exact_verifier(p, pmeas)))

lookup_ok = exact_verifier(lookup_pub, pmeas)
opt_ok = exact_verifier(opt_pub, pmeas)

# Prospective evaluation on fresh ligands (what D3R actually does)
trials = 200
acc = {'lookup': 0.0, 'optimum': 0.0, 'scorer': 0.0}
for _ in range(trials):
    f, t, m = make_set(rng, N)
    # lookup has no labels for unseen ligands -> arbitrary output
    lk = [rng.random() for _ in range(N)]
    op = list(t)
    sc = [x + rng.gauss(0, SIGMA_MODEL) for x in t]
    acc['lookup'] += tau_a(lk, m)
    acc['optimum'] += tau_a(op, m)
    acc['scorer'] += tau_a(sc, m)
for k in acc:
    acc[k] /= trials

print('\n=== Prospective (fresh ligands, mean Kendall tau over %d trials) ===' % trials)
for k, v in acc.items():
    print('%-8s mean tau = %.4f' % (k, v))

# Noise ceiling: even the exact latent truth cannot reach tau=1
ceil = 2 / math.pi * math.asin(1.0)  # placeholder to keep math used
print('\nNoise ceiling: true-affinity ranking tau vs noisy labels = %.4f (<1), so no truthful ranking can pass a zero-tolerance check.' % acc['optimum'])

assert lookup_ok is True, 'lookup should pass exact check'
assert opt_ok is False, 'true optimum should fail exact check'
assert acc['optimum'] < 0.95
assert abs(acc['lookup']) < 0.1
assert acc['scorer'] > 0.3
print('\nPROOF: exact verifier accepts a zero-information memorising table (tau=1.0 on public set, ~%.2f prospectively) and rejects the true-affinity optimum (tau=%.2f). Exact/zero-approximation verification is mismatched to this empirical, noisy, prospective problem.' % (acc['lookup'], acc['optimum']))
