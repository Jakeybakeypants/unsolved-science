import itertools
import json

spec = {
    'id': 'SOC-20560',
    'title': 'The "long march" of aggregation: legislative innovations and unsolved problems',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2008, 0 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20560',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== CHECK 1: statement/criteria contain no problem-specific, testable content ===')
stop = {'the', 'of', 'and', 'a', 'in', 'for', 'to', 'on', 'long', 'march'}
title_words = {w.strip('":,.').lower() for w in spec['title'].split()} - stop
stmt_words = {w.strip('":,.()>').lower() for w in (spec['statement'] + ' ' + spec['criteria']).split()}
overlap = sorted(title_words & stmt_words)
print('title content words :', sorted(title_words))
print('overlap with statement+criteria:', overlap, '-> count =', len(overlap))
metric_words = ['threshold', 'error', 'accuracy', 'tolerance', 'metric', 'bound', 'p<', 'score',
                'rule', 'axiom', 'welfare', 'definition', 'dataset', 'baseline']
found = [m for m in metric_words if m in (spec['statement'] + spec['criteria']).lower()]
print('measurable-criterion words found:', found, '-> count =', len(found))
assert len(overlap) == 0 and len(found) == 0

print()
print('=== CHECK 2: tier / adapter / domain mismatch ===')
print('tier:', spec['tier'], '| adapter:', spec['adapter'], '| domain:', spec['domain'])
print('verifier_repo is pending:', 'pending' in spec['verifier_repo'])
crit = spec['criteria'].lower()
print("lab stage is optional ('lab confirmation or expert review'):", ' or expert review' in crit)
print('Stage-1 "in-silico screening" has no named observable, simulator or dataset:',
      not any(k in crit for k in ['simulat', 'dataset', 'model', 'observable']))


def naive_peer_review_gate(submission_text):
    # The only machine-checkable content in the spec: a stage-2 'expert review' flag.
    return bool(submission_text.strip())


for s in ['asserted breakthrough with no data', 'aggregation is solved: 42']:
    print('naive gate accepts', repr(s), '->', naive_peer_review_gate(s))

print()
print('=== CHECK 3: "aggregation" is unidentifiable without a named aggregation rule ===')
cands = 'ABC'
rankings = list(itertools.permutations(cands))


def winners(profile):
    plur = {c: 0 for c in cands}
    veto = {c: 0 for c in cands}
    borda = {c: 0 for c in cands}
    pair = {(x, y): 0 for x in cands for y in cands if x != y}
    for r, w in zip(rankings, profile):
        plur[r[0]] += w
        veto[r[-1]] += w
        for i, c in enumerate(r):
            borda[c] += (2 - i) * w
        for i in range(3):
            for j in range(i + 1, 3):
                pair[(r[i], r[j])] += w
    out = {}

    def uniq(d, best=max):
        v = best(d.values())
        t = [c for c in d if d[c] == v]
        return t[0] if len(t) == 1 else None

    out['plurality'] = uniq(plur)
    out['borda'] = uniq(borda)
    out['antiplurality'] = uniq(veto, best=min)
    cw = [c for c in cands if all(pair[(c, o)] > pair[(o, c)] for o in cands if o != c)]
    out['condorcet'] = cw[0] if cw else None
    return out


best = None
for profile in itertools.product(range(0, 6), repeat=6):
    if sum(profile) == 0:
        continue
    w = winners(profile)
    if any(v is None for v in w.values()):
        continue
    n = len(set(w.values()))
    key = (n, -sum(profile))
    if best is None or key > best[0]:
        best = (key, profile, w)
    if n >= 3 and sum(profile) <= 12:
        break

(nd, _), profile, w = best
print('profile weights over', [''.join(r) for r in rankings], '=', profile)
print('winners by rule:', json.dumps(w))
print('distinct winners from the SAME ballots:', nd)
assert nd >= 2

print()
print('CONCLUSION: SOC-20560 as specified (title + template statement + generic criteria)')
print('names no aggregation operator, data, metric or acceptance threshold. Different')
print('defensible readings of "aggregation" give different outcomes on identical inputs,')
print('and the only gate is a free-form peer-review flag that accepts any non-empty claim.')
print('VERIFIED: spec is not objectively verifiable.')
