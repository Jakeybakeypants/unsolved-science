import math
import random

# Pure-stdlib demonstration (no numpy needed).
# LIFE-20021 = ChIP-seq (sequencing chromatin surrogates) design/analysis perspective.
# verification: tier3_hybrid_lab / protocol_peer_review / criteria = generic two-stage template.
# The criteria name no observable, null model, FDR definition, control, dataset, threshold or seed.
# Demo: two 'reproducible in-silico screens' both claim FDR 5%, but realized FDR differs hugely.

SPEC = {
    'id': 'LIFE-20021',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20021',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2012, 5 citations) in Biomedical Sciences > Genetics & Genomic Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

# Part 1: the spec contains no quantitative content at all.
text = SPEC['criteria'] + ' ' + SPEC['statement']
digits_in_criteria = sum(ch.isdigit() for ch in SPEC['criteria'])
required_terms = ['FDR', 'peak', 'input', 'control', 'threshold', 'replicate', 'IDR', 'seed', 'dataset', 'ChIP', 'motif']
missing = [t for t in required_terms if t.lower() not in text.lower()]
print('digits in criteria:', digits_in_criteria)
print('required design/analysis terms absent from spec:', len(missing), 'of', len(required_terms), missing)
print('verifier_repo is pending:', 'pending' in SPEC['verifier_repo'])

# Part 2: simulate ChIP-seq window counts with ground truth.
def rpois(rng, lam):
    if lam < 30:
        L = math.exp(-lam)
        k = 0
        p = 1.0
        while True:
            p *= rng.random()
            if p <= L:
                return k
            k += 1
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))

def pois_sf(k, lam):
    # P(X >= k)
    if k <= 0:
        return 1.0
    logp = -lam + k * math.log(lam) - math.lgamma(k + 1)
    term = math.exp(logp)
    total = term
    j = k
    while True:
        j += 1
        term *= lam / j
        total += term
        if term < 1e-14 * total or j > k + 2000:
            break
    return min(1.0, total)

def bh(pvals, alpha):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    cut = -1
    for rank, i in enumerate(order, 1):
        if pvals[i] <= alpha * rank / m:
            cut = rank
    return set(order[:cut]) if cut > 0 else set()

def run(seed):
    rng = random.Random(seed)
    n = 20000
    n_true = 200
    ratio = 10.0  # input depth / ChIP depth
    bg = [5.0 * math.exp(rng.gauss(-0.32, 0.8)) for _ in range(n)]  # open-chromatin/mappability bias
    truth = set(rng.sample(range(n), n_true))
    chip = []
    inp = []
    for i in range(n):
        lam = bg[i] * (5.0 if i in truth else 1.0)
        chip.append(rpois(rng, lam))
        inp.append(rpois(rng, bg[i] * ratio))
    gmean = sum(chip) / n
    # Screen A: global-Poisson null (no control), nominal BH FDR 5%
    pa = [pois_sf(chip[i], gmean) for i in range(n)]
    # Screen B: local-lambda null from input control, nominal BH FDR 5%
    pb = []
    for i in range(n):
        lam_loc = max(inp[i] / ratio, 1.0, 0.0)
        pb.append(pois_sf(chip[i], lam_loc))
    out = {}
    for name, p in (('A_global_null', pa), ('B_input_control', pb)):
        calls = bh(p, 0.05)
        fp = len(calls - truth)
        tp = len(calls & truth)
        fdr = fp / len(calls) if calls else 0.0
        out[name] = (len(calls), tp, fp, fdr)
    return out

results = {}
for seed in (1, 2, 3):
    r = run(seed)
    results[seed] = r
    for name, (nc, tp, fp, fdr) in r.items():
        print('seed', seed, name, 'calls', nc, 'TP', tp, 'FP', fp, 'realized FDR %.3f' % fdr, '(nominal 0.050)')

avgA = sum(results[s]['A_global_null'][3] for s in results) / 3
avgB = sum(results[s]['B_input_control'][3] for s in results) / 3
print('mean realized FDR: screen A %.3f, screen B %.3f' % (avgA, avgB))

# Both screens are 'reproducible in-silico screening' under the criteria text and both report
# nominal FDR 5%; the spec cannot tell them apart. A also reports more 'binding sites'.
assert digits_in_criteria == 0
assert len(missing) >= 8
assert avgA > 0.25 and avgA > 2 * avgB
print('PROOF: criteria are metric-free; an uncontrolled global-null screen with a false 5% FDR claim')
print('is indistinguishable under the spec from a control-aware screen, and the lab stage is not machine-enforced.')
