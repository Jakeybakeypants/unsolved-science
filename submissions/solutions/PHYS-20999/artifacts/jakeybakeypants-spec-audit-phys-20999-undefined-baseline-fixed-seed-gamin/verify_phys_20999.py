import math
import random

# Pure-stdlib repro (no numpy needed).

SPEC = {
    'id': 'PHYS-20999',
    'title': 'Microworld_60. Unsolved Problems of Physics_ 20 XXX. "COLD" Neutron-Photon Synthesis Stimulant Solar Radiation, the Explosion of the "HYDROGEN" Bomb, the Vilyuy Explosion and Energy Release in the Reactor on Light Nuclei',
    'domain': 'Physical Sciences',
    'field': 'Earth & Planetary Sciences',
    'subfield': 'Mineralogy & Petrology',
    'statement': 'Peer-reviewed open frontier (2020, 0 citations) in Earth & Planetary Sciences > Mineralogy & Petrology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier2_simulation',
    'adapter': 'docker_benchmark',
    'verifier_repo': 'verifiers/pending/phys-20999',
    'criteria': 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.',
}


def section(t):
    print()
    print('=== ' + t + ' ===')


# ---------------------------------------------------------------
# Part 1: metadata / specification checks computed from the spec
# ---------------------------------------------------------------
section('1. Spec content checks')
t = SPEC['title'].lower()
nuclear_terms = ['neutron', 'photon', 'synthesis', 'hydrogen', 'bomb', 'reactor', 'light nuclei', 'explosion']
hits = [w for w in nuclear_terms if w in t]
mineral_terms = ['mineral', 'petrol', 'rock', 'crystal', 'magma']
min_hits = [w for w in mineral_terms if w in t]
print('nuclear/fusion terms in title      :', hits)
print('mineralogy terms in title          :', min_hits)
print('assigned subfield                  :', SPEC['subfield'])
mismatch = len(hits) >= 4 and len(min_hits) == 0
print('title/subfield mismatch           :', mismatch)

stmt = SPEC['statement'].lower()
has_quantity = any(k in stmt for k in ['yield', 'cross section', 'mev', 'rate', 'energy', 'measure', 'metric', 'threshold'])
print('statement defines a measurable quantity:', has_quantity)
crit = SPEC['criteria'].lower()
has_metric = any(k in crit for k in ['rmse', 'mse', 'error', 'score', 'metric', 'tolerance', 'p-value', '%'])
print('criteria define a metric/threshold      :', has_metric)
print('verifier is pending (no code to audit)   :', 'pending' in SPEC['verifier_repo'])
assert mismatch and not has_quantity and not has_metric


# ---------------------------------------------------------------
# Part 2: fixed-seed benchmark can be beaten by memorisation
# ---------------------------------------------------------------
def poisson(rng, lam):
    L = math.exp(-lam)
    k = 0
    p = 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


def make_instances(seed, n=300):
    rng = random.Random(seed)
    lams = [rng.uniform(2.0, 20.0) for _ in range(n)]
    obs = [poisson(rng, l) for l in lams]
    return lams, obs


def mse(est, truth):
    return sum((a - b) ** 2 for a, b in zip(est, truth)) / len(truth)


FIXED_SEED = 12345
fix_lams, fix_obs = make_instances(FIXED_SEED)


def honest_solver(obs):
    # generic estimator: uses only the data it is given
    return [float(o) for o in obs]


MEMO_TABLE = list(fix_lams)  # 'container' ships answers for the known seed


def memorizer_solver(obs):
    return [MEMO_TABLE[i % len(MEMO_TABLE)] for i in range(len(obs))]


section('2. Fixed-seed benchmark vs memorising container')
h_fixed = mse(honest_solver(fix_obs), fix_lams)
m_fixed = mse(memorizer_solver(fix_obs), fix_lams)
print('fixed seed  : honest MSE = %.3f   memorizer MSE = %.3f' % (h_fixed, m_fixed))

h_list, m_list = [], []
for s in range(1, 21):
    lam, ob = make_instances(1000 + s)
    h_list.append(mse(honest_solver(ob), lam))
    m_list.append(mse(memorizer_solver(ob), lam))
h_fresh = sum(h_list) / len(h_list)
m_fresh = sum(m_list) / len(m_list)
print('fresh seeds : honest MSE = %.3f   memorizer MSE = %.3f' % (h_fresh, m_fresh))
print('memorizer "beats" the raw-count baseline on fixed seed:', m_fixed < h_fixed)
print('memorizer loses on fresh seeds                       :', m_fresh > h_fresh)
assert m_fixed == 0.0 and m_fixed < h_fixed and m_fresh > 2 * h_fresh


# ---------------------------------------------------------------
# Part 3: "the public baseline" is undefined -> verdict is arbitrary
# ---------------------------------------------------------------
def baseline_zero(obs):
    return [0.0] * len(obs)


def baseline_raw(obs):
    return [float(o) for o in obs]


def baseline_shrink(obs):
    n = len(obs)
    m = sum(obs) / n
    s2 = sum((o - m) ** 2 for o in obs) / (n - 1)
    w = max(0.0, 1.0 - m / s2)
    return [m + w * (o - m) for o in obs]


def weak_solver(obs):
    return [11.0] * len(obs)  # a trivial constant guess


section('3. Same submission, three admissible readings of "public baseline"')
lam, ob = make_instances(777)
score = mse(weak_solver(ob), lam)
verdicts = {}
for name, b in [('constant-zero', baseline_zero), ('raw-count', baseline_raw), ('shrinkage', baseline_shrink)]:
    bs = mse(b(ob), lam)
    verdicts[name] = score < bs
    print('baseline %-14s MSE=%8.3f  submission MSE=%8.3f  beats=%s' % (name, bs, score, score < bs))
assert verdicts['constant-zero'] and not verdicts['raw-count'] and not verdicts['shrinkage']
print()
print('Pass/fail flips with the unspecified baseline choice; and a lookup table trivially wins a fixed-seed run.')
print('RESULT: spec admits gaming (no metric, no baseline, fixed seed, off-topic subfield, pending verifier).')
