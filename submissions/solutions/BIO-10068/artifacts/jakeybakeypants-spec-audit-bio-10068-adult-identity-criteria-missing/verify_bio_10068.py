import random

spec = {
    'id': 'BIO-10068',
    'title': 'Adult form of Planctosphaera pelagica, a hemichordate known, as of 2023, only by its tornaria...',
    'subfield': 'Microbiology',
    'statement': 'Adult form of Planctosphaera pelagica, a hemichordate known, as of 2023, only by its tornaria larvae. Due to differences between larvae of acorn worms and that of Planctosphaera pelagica, Planctosphaera is sometimes given its own class.',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/bio-10068',
}

print('=== Check 1: metadata / taxonomy ===')
print('title truncated with ellipsis:', spec['title'].endswith('...'), '| title length', len(spec['title']))
animal_terms = [t for t in ('hemichordate', 'tornaria', 'acorn worm', 'larvae') if t in spec['statement']]
print('subfield =', spec['subfield'], '| animal-phylum (metazoan) terms in statement:', animal_terms)
print('=> metazoan zoology problem filed under Microbiology:', spec['subfield'] == 'Microbiology' and len(animal_terms) > 0)

print('\n=== Check 2: acceptance criteria content ===')
required_concepts = ['barcode', 'COI', '18S', 'sequence', 'identity', 'threshold', 'voucher', 'metamorphosis',
                     'rearing', 'morpholog', 'accession', 'negative control', 'species']
missing = [c for c in required_concepts if c.lower() not in spec['criteria'].lower()]
print('criteria text:', spec['criteria'])
print('required evidentiary concepts absent: %d / %d' % (len(missing), len(required_concepts)))
print('missing:', missing)
print('verifier is placeholder:', 'pending' in spec['verifier_repo'], '| adapter:', spec['adapter'])

print('\n=== Check 3: threshold-free larva->adult molecular matching accepts anything ===')
# Simulate a barcode-matching acceptance rule with no identity threshold or negative control.
random.seed(0)
L, NREF, NQ = 200, 40, 40
root = [random.randrange(4) for _ in range(L)]

def diverge(seq, d):
    return [random.randrange(4) if random.random() < d else x for x in seq]

refs = [diverge(root, 0.35) for _ in range(NREF)]          # 'known adult hemichordates'
queries_true = [diverge(root, 0.35) for _ in range(NQ)]    # homologous queries
queries_junk = [[random.randrange(4) for _ in range(L)] for _ in range(NQ)]  # unrelated random sequences (negative control)

def ident(a, b):
    return sum(1 for x, y in zip(a, b) if x == y) / L

def best_identity(q):
    return max(ident(r, q) for r in refs)

b_true = [best_identity(q) for q in queries_true]
b_junk = [best_identity(q) for q in queries_junk]
mean = lambda v: sum(v) / len(v)
print('mean best-hit identity, homologous query: %.3f' % mean(b_true))
print('mean best-hit identity, random junk query: %.3f' % mean(b_junk))
print('nearest-neighbour rule (no threshold) assigns an adult to %.0f%% of junk queries' % (100.0 * sum(1 for b in b_junk if b > 0) / NQ))
thr = 0.97
print('with an explicit >=%.2f identity threshold: junk accepted %.0f%%, homologous accepted %.0f%%' % (
    thr, 100.0 * sum(1 for b in b_junk if b >= thr) / NQ, 100.0 * sum(1 for b in b_true if b >= thr) / NQ))
print('Note: the spec fixes no threshold, no marker, and no rule for a larva that matches a KNOWN enteropneust.')
print('\nCONCLUSION: the spec defines no objective success predicate; claims depend on unspecified reviewer judgement.')
