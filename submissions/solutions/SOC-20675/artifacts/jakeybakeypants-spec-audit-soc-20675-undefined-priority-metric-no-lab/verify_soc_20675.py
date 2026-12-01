import statistics

# SOC-20675 spec audit: the spec never defines 'relevance' or 'priority', the aggregation rule,
# or the rank-agreement statistic. The data below are small hand-built Likert (1-5) response sets.
# They show that the headline conclusion flips with an unconstrained analyst choice.
# Stdlib only, deterministic, no randomness.

def mean(v):
    return sum(v) / len(v)

def median(v):
    return statistics.median(v)

def top2box(v):
    return sum(1 for x in v if x >= 4) / len(v)

AGG = {'mean': mean, 'median': median, 'top2box': top2box}

def scores(d, f):
    return {k: f(v) for k, v in d.items()}

def tops(s):
    m = max(s.values())
    return '/'.join(sorted(k for k, v in s.items() if v == m))

def tau(a, b):
    keys = sorted(a)
    c = d = 0
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            s = (a[keys[i]] - a[keys[j]]) * (b[keys[i]] - b[keys[j]])
            if s > 0:
                c += 1
            elif s < 0:
                d += 1
    return (c - d) / (c + d) if (c + d) else 0.0

# Two AI tools X, Y rated by 10 respondents per parliament.
greece_rel = {'X': [4] * 6 + [1] * 4, 'Y': [5] * 5 + [3] * 5}
arg_rel = {'X': [4] * 10, 'Y': [3] * 10}
greece_pri = {'X': [5] * 10, 'Y': [2] * 10}

print('== Spec facts ==')
criteria = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
print('tier=tier3_hybrid_lab adapter=protocol_peer_review verifier_repo=verifiers/pending/soc-20675')
print('criteria mentions lab confirmation:', 'lab confirmation' in criteria,
      '| domain is a parliamentary comparison (no wet lab exists)')

print('\n== Same raw data, three aggregation rules ==')
res = {}
for name, f in AGG.items():
    g = scores(greece_rel, f)
    a = scores(arg_rel, f)
    t = tau(g, a)
    res[name] = (tops(g), tops(a), t)
    print(name, 'Greece top:', tops(g), 'Argentina top:', tops(a), 'Kendall tau(Greece,Argentina):', round(t, 3))

print('\n== Relevance vs priority conflated (Greece, mean) ==')
top_rel = tops(scores(greece_rel, mean))
top_pri = tops(scores(greece_pri, mean))
print('top by relevance:', top_rel, '| top by priority:', top_pri)

# Assertions (hand-verified)
assert res['mean'][0] == 'Y' and res['top2box'][0] == 'X'
assert res['mean'][2] == -1.0, res['mean']
assert res['top2box'][2] == 1.0, res['top2box']
assert top_rel == 'Y' and top_pri == 'X'

print('\nPROOF: identical responses give tau=-1 (parliaments disagree) under mean')
print('and tau=+1 (parliaments agree) under top-2-box. Greece top tool flips Y->X')
print('between mean and top-2-box, and between relevance and priority.')
print('A peer-review adapter with no fixed metric accepts either conclusion.')
