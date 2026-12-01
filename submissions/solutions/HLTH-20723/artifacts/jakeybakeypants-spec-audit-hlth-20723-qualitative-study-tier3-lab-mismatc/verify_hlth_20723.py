import math
import random

SPEC = {
    'title': 'Physiotherapy Work Related Well-being: a documentary analysis of the open question data from the YourvieWS survey',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20723',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2024, 0 citations) in Medicine & Clinical Sciences > Psychiatry & Mental Health. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

print('=== PART 1: lint of the verification criteria against the actual study design ===')
text = (SPEC['criteria'] + ' ' + SPEC['statement']).lower()
digits = sum(ch.isdigit() for ch in SPEC['criteria'])
required = ['kappa', 'agreement', 'threshold', 'codebook', 'sample', 'n=', 'seed', 'dataset', 'corpus', 'theme', 'response', 'question']
missing = [t for t in required if t not in text]
print('numeric digits in criteria text :', digits)
print('required spec terms missing     : %d of %d -> %s' % (len(missing), len(required), missing))
print('criteria demands a lab step     :', 'lab' in text)
print('title says qualitative/documentary survey analysis:', 'documentary analysis' in SPEC['title'].lower())
print('verifier_repo is pending stub    :', 'pending' in SPEC['verifier_repo'])
assert digits == 0 and len(missing) == len(required)

print()
print('=== PART 2: criteria as literally written accept contradictory / empty claims ===')

def literal_verifier(sub):
    stage1 = bool(sub.get('stage1_screen_ran'))
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2

sub_empty = {'stage1_screen_ran': True, 'expert_review': True, 'themes': {}}
sub_a = {'stage1_screen_ran': True, 'expert_review': True, 'themes': {'Organisational': 'dominant'}}
sub_b = {'stage1_screen_ran': True, 'expert_review': True, 'themes': {'Workload': 'dominant'}}
res = [literal_verifier(s) for s in (sub_empty, sub_a, sub_b)]
print('empty-theme submission accepted :', res[0])
print('coarse-codebook claim accepted  :', res[1])
print('fine-codebook claim accepted    :', res[2])
assert all(res)

print()
print('=== PART 3: headline result is unidentifiable without a fixed codebook ===')
TOPICS = ['workload', 'pay', 'autonomy', 'flexibility', 'colleagues', 'patients', 'burnout', 'training']
W = [0.22, 0.12, 0.10, 0.08, 0.12, 0.10, 0.16, 0.10]
CODEBOOK_A = {'workload': 'Organisational', 'pay': 'Organisational', 'autonomy': 'Organisational', 'flexibility': 'Organisational',
              'colleagues': 'Interpersonal', 'patients': 'Interpersonal', 'burnout': 'Personal', 'training': 'Personal'}
CODEBOOK_B = {t: t.capitalize() for t in TOPICS}

def sample_topics(rng):
    r = rng.random()
    k = 1 if r < 0.5 else (2 if r < 0.85 else 3)
    chosen = set()
    while len(chosen) < k:
        avail = [(t, w) for t, w in zip(TOPICS, W) if t not in chosen]
        total = sum(w for _, w in avail)
        x = rng.random() * total
        acc = 0.0
        pick = avail[-1][0]
        for t, w in avail:
            acc += w
            if x <= acc:
                pick = t
                break
        chosen.add(pick)
    return chosen

def top_theme(corpus, book):
    counts = {}
    for topics in corpus:
        for th in set(book[t] for t in topics):
            counts[th] = counts.get(th, 0) + 1
    th = max(counts, key=counts.get)
    return th, counts[th] / len(corpus)

def kappa(a, b):
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pa = sum(a) / n
    pb = sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe)

N = 400
A_prev = []
B_prev = []
kaps = []
narrow_p = []
broad_p = []
for seed in range(20):
    rng = random.Random(1000 + seed)
    corpus = [sample_topics(rng) for _ in range(N)]
    A_prev.append(top_theme(corpus, CODEBOOK_A)[1])
    B_prev.append(top_theme(corpus, CODEBOOK_B)[1])
    narrow = [1 if 'workload' in t else 0 for t in corpus]
    broad = [1 if (t & {'workload', 'autonomy', 'flexibility'}) else 0 for t in corpus]
    kaps.append(kappa(narrow, broad))
    narrow_p.append(sum(narrow) / N)
    broad_p.append(sum(broad) / N)

print('same 20 synthetic corpora of %d free-text responses each (identical latent content):' % N)
print('top-theme prevalence, coarse 3-theme codebook : min %.3f max %.3f' % (min(A_prev), max(A_prev)))
print('top-theme prevalence, fine 8-theme codebook   : min %.3f max %.3f' % (min(B_prev), max(B_prev)))
print('theme named Workload, narrow vs broad definition: prevalence %.3f vs %.3f' % (sum(narrow_p) / 20, sum(broad_p) / 20))
print('Cohen kappa between the two Workload definitions: mean %.3f (max %.3f)' % (sum(kaps) / 20, max(kaps)))
print('gap between coarse and fine headline prevalence : %.3f' % (min(A_prev) - max(B_prev)))
assert min(A_prev) > max(B_prev) + 0.2
assert max(kaps) < 0.8

print()
print('CONCLUSION: the same data give a headline theme prevalence of about %.0f%% or about %.0f%% depending on an unspecified codebook,' % (100 * sum(A_prev) / 20, 100 * sum(B_prev) / 20))
print('the criteria contain no codebook, agreement metric, threshold, or dataset, and demand a lab step that cannot exist for a survey text study.')
print('LOOPHOLE CONFIRMED')
