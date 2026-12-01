import math

# Spec fields copied from the LIFE-20204 catalog entry
spec = {
    'title': 'Efficiency and unsolved problems of land reclamation in the Non-Black Earth Region',
    'subfield': 'Agricultural Economics & Policy',
    'statement': 'Peer-reviewed open frontier (2020, 3 citations) in Agricultural Sciences > Agricultural Economics & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20204',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== Check 1: does the spec contain any checkable quantity? ===')
quant_words = ['hectare', 'ha ', 'ruble', 'usd', 'npv', 'irr', 'ratio', 'yield',
               'threshold', 'discount', 'tonne', '%', 'dataset', 'baseline']
text = (spec['statement'] + ' ' + spec['criteria'] + ' ' + spec['title']).lower()
found = [w for w in quant_words if w in text]
print('quantitative / metric terms found in statement+criteria+title:', found)
assert found == []
print('verifier_repo is a pending stub:', 'pending' in spec['verifier_repo'])

print()
print('=== Check 2: tier / observable mismatch ===')
lab_ok = 'lab' in spec['tier'] and 'Economics' in spec['subfield']
print('tier requires lab confirmation:', 'lab' in spec['tier'],
      '| subfield is economics/policy:', 'Economics' in spec['subfield'])
print('No assay, organism, plot trial or instrument is named, so stage 2 has no defined observable.')
assert lab_ok

print()
print('=== Check 3: "efficiency" is not identified; the winner depends on the metric ===')
# Two hypothetical reclamation projects (illustrative, normalized units)
T = 40
projects = {'A': (100.0, 12.0), 'B': (30.0, 5.0)}  # (capex, annual net benefit)

def annuity(r, n):
    return n if r == 0 else (1 - (1 + r) ** (-n)) / r

def npv(p, r):
    c, b = p
    return b * annuity(r, T) - c

def bcr(p, r):
    c, b = p
    return b * annuity(r, T) / c

def irr(p):
    lo, hi = 1e-6, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(p, mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo

metrics = {
    'NPV@3%': lambda p: npv(p, 0.03),
    'NPV@10%': lambda p: npv(p, 0.10),
    'BCR@3%': lambda p: bcr(p, 0.03),
    'IRR': irr,
}
winners = {}
for name, f in metrics.items():
    vals = {k: f(v) for k, v in projects.items()}
    w = max(vals, key=vals.get)
    winners[name] = w
    print(f'{name:8s} A={vals["A"]:9.4f}  B={vals["B"]:9.4f}  -> most "efficient": {w}')

assert len(set(winners.values())) == 2
print()
print('RESULT: the same data yields opposite efficiency rankings depending on an unstated metric/discount rate.')
print('A submitter can pick the metric that favors their preferred project; nothing in the spec forbids this.')
print('Combined with a pending verifier and a generic template criterion, protocol_peer_review has no')
print('machine-checkable acceptance function: any submission is equally (in)valid.')
