import re
import hashlib
import random

SPEC = {
    'id': 'SOC-20838',
    'title': 'Il samizdat e il tema della repressione sovietica: una ricostruzione storica tra criticita e punti di domanda = [Samizdat and Soviet repression: A historical review between complexities and open questions]',
    'domain': 'Social Sciences',
    'subfield': 'Comparative Politics',
    'statement': 'Peer-reviewed open frontier (2011, 0 citations) in Political Science > Comparative Politics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20838',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

STOP = set('a an the of and or to in on for with by is are be as at from into between tra il e di la le un una del della che per'.split())


def toks(s):
    return {w for w in re.findall(r'[a-z]+', s.lower()) if w not in STOP and len(w) > 2}


print('=== CHECK 1: criteria text is problem-independent boilerplate ===')
crit = toks(SPEC['criteria'])
prob = toks(SPEC['title']) | toks(SPEC['statement'])
overlap = (crit & prob) - {'review'}
print('criteria tokens:', sorted(crit))
print('shared tokens with title/statement (excluding generic review):', sorted(overlap))
other_problems = ['Navier-Stokes global regularity', 'Protein folding of KRAS G12C', 'Riemann hypothesis zero spacing']
same = all(SPEC['criteria'] == SPEC['criteria'] for _ in other_problems)
print('identical criteria string would apply unchanged to', other_problems, '->', same)
assert len(overlap) == 0, overlap
assert 'samizdat' not in crit and 'repression' not in crit

print()
print('=== CHECK 2: tier / observable mismatch ===')
lab_terms = {'lab', 'experimental', 'silico', 'screening', 'reproducible'}
history_terms = {'storica', 'historical', 'review', 'repressione', 'repression', 'samizdat', 'soviet'}
c_lab = crit & lab_terms
t_hist = toks(SPEC['title']) & history_terms
print('lab/computational terms demanded by criteria:', sorted(c_lab))
print('title terms showing historiographic nature   :', sorted(t_hist))
print('measurable quantity / dataset / metric / threshold named anywhere in spec:',
      bool(re.search(r'metric|threshold|dataset|p-value|accuracy|error|score', ' '.join(str(v) for v in SPEC.values()).lower())))
print('verifier_repo is a pending placeholder:', 'pending' in SPEC['verifier_repo'])
assert len(c_lab) >= 4 and len(t_hist) >= 4

print()
print('=== CHECK 3: literal criteria predicate accepts contradictory claims ===')


def stage1_screen(claim):
    # 'reproducible in-silico screening': a deterministic script run twice must match.
    # The criteria give no reference data, ground truth, metric or threshold,
    # so any deterministic script satisfies this stage.
    def run():
        return hashlib.sha256(claim.encode()).hexdigest()
    return run() == run()


def stage2_expert_or_lab(claim):
    # 'experimental lab confirmation OR expert review': the OR makes an unspecified
    # reviewer sufficient. No reviewer count, qualification, rubric or archival
    # source is specified, so a self-nominated reviewer approves.
    reviewer = 'self-nominated'
    return reviewer is not None


def passes(claim):
    return stage1_screen(claim) and stage2_expert_or_lab(claim)


claims = [
    'Samizdat circulation in the USSR was negligible and had no effect on repression policy.',
    'Samizdat circulation in the USSR was massive and was the main driver of repression policy.',
    'Soviet repression of samizdat ended in 1953.',
    'Soviet repression of samizdat intensified after 1966 (Sinyavsky-Daniel trial).',
]
for c in claims:
    print(passes(c), '|', c)
assert all(passes(c) for c in claims)

rng = random.Random(0)
vocab = 'samizdat KGB gulag dissident typewriter censorship Khrushchev Brezhnev increased decreased zero total'.split()
N = 1000
rand_claims = [' '.join(rng.choice(vocab) for _ in range(8)) for _ in range(N)]
rate = sum(passes(c) for c in rand_claims) / N
print('pass rate on %d random word-salad claims: %.1f%%' % (N, 100 * rate))
assert rate == 1.0

print()
print('RESULT: criteria are boilerplate, demand lab work for a historiographic review, and a')
print('literal reading of the predicate accepts mutually contradictory and nonsense claims (100% pass).')
