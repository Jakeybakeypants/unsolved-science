import math
from statistics import NormalDist

# Pure standard library on purpose: the previous attempt died on a missing numpy.

SPEC = {
    'id': 'HLTH-20202',
    'title': 'Fat in the heart. A feature unique to the human species? Observational reflections on an unsolved problem.',
    'statement': ('Peer-reviewed open frontier (1999, 63 citations) in Medicine & Clinical Sciences > '
                  'Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20202',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

print('=== PART A: textual audit of the spec fields ===')
crit = SPEC['criteria'].lower()
stmt = SPEC['statement'].lower()
title = SPEC['title'].lower()
must_have = ['species', 'threshold', 'define', 'prevalence', 'sample size', 'n =', 'alpha',
             'epicardial', 'intramyocardial', 'adipose', 'lipid', 'histolog', 'dataset', 'false']
missing = [t for t in must_have if t not in crit and t not in stmt]
print('title asks a yes/no universal claim:', '?' in title and 'unique' in title)
print('digits in criteria (any numeric threshold?):', sum(ch.isdigit() for ch in crit))
print('criteria offers disjunction lab OR expert review:', ' or ' in crit)
print('verifier is a pending placeholder:', 'pending' in SPEC['verifier_repo'])
print('statement restates the title question:', 'fat' in stmt or 'heart' in stmt)
print('concrete terms absent from statement+criteria:', missing)
assert ' or ' in crit and 'pending' in SPEC['verifier_repo']
assert sum(ch.isdigit() for ch in crit) == 0
assert len(missing) == len(must_have)

print()
print('=== PART B: a negative sampling result cannot establish uniqueness ===')
# Uniqueness means no non-human species shows cardiac fat. Under the spec, any
# finite-sample all-zero result can be submitted as supporting evidence.
# P(all-zero | true prevalence p, n animals per species, S species) = (1-p)^(n*S)
def p_all_zero(p, n, S):
    return (1.0 - p) ** (n * S)

print('%8s %5s %4s %18s' % ('prev p', 'n', 'S', 'P(false uniqueness)'))
rows = []
for p in (0.02, 0.05, 0.10, 0.20):
    for n, S in ((10, 1), (10, 3), (30, 3)):
        v = p_all_zero(p, n, S)
        rows.append((p, n, S, v))
        print('%8.2f %5d %4d %18.4f' % (p, n, S, v))

needed = {p: math.ceil(math.log(0.05) / math.log(1 - p)) for p in (0.01, 0.02, 0.05)}
print('animals per species needed for 95%% power to detect prevalence p: %s' % needed)
print('rule-of-three 95%% upper bound on prevalence after 0/20 positives: %.3f' % (3.0 / 20))

false_unique = p_all_zero(0.05, 10, 1)
assert false_unique > 0.55      # a 10-animal necropsy of one species 'confirms' uniqueness >55% of the time
assert p_all_zero(0.10, 10, 3) < 0.05 and p_all_zero(0.05, 30, 3) < 0.02
assert needed[0.01] > 290

print()
print('=== PART C: the verdict flips with the undefined observable threshold ===')
# ILLUSTRATIVE SYNTHETIC DATA (deterministic quantiles, no RNG): the spec never fixes
# WHICH observable 'fat in the heart' means (epicardial fat fraction, intramyocardial
# lipid, lipomatosis cordis, fatty RV infiltration) or a cutoff, so each definition or
# threshold is a different problem. Fake cardiac-fat fraction for 40 non-human species
# and one human value:
N = 40
nd = NormalDist()
frac = [0.05 * math.exp(0.8 * nd.inv_cdf((i + 0.5) / N)) for i in range(N)]
human = 0.45
max_nh = max(frac)

def unique_verdict(t):
    n_nonhuman = sum(1 for f in frac if f >= t)
    return human >= t and n_nonhuman == 0

grid = [0.01 * k for k in range(1, 61)]
verd = [unique_verdict(t) for t in grid]
print('max non-human fraction = %.3f, human = %.2f' % (max_nh, human))
for t in (0.02, 0.05, 0.10, 0.20, 0.30, 0.35, 0.45, 0.50):
    print('threshold %.2f -> unique to humans? %s' % (t, unique_verdict(t)))
n_true = sum(verd)
n_false = len(verd) - n_true
print('thresholds on grid giving True: %d, False: %d' % (n_true, n_false))
assert n_true > 0 and n_false > 0   # both answers reachable, so the claim is not well posed
assert unique_verdict(0.35) and not unique_verdict(0.05)

print()
print('LOOPHOLE CONFIRMED: no observable, cutoff, species set, sample size or error rate is')
print('specified; criteria cannot be falsified; the verifier is a pending placeholder.')
