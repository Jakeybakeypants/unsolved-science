import itertools
from fractions import Fraction

# Part 1: the 'exact_numeric_verifier' criteria never name a target, so any
# exact identity satisfies them.
claim_lhs = Fraction(1, 3) + Fraction(2, 3)
claim_rhs = Fraction(1)
exact_pass = (claim_lhs == claim_rhs)
print('Part 1: unrelated exact identity 1/3+2/3==1 passes zero-approximation check:', exact_pass)
print('         (nothing in FORM-20944 criteria ties the check to diarization)')

# Part 2: the survey's central observable (Diarization Error Rate) is not
# uniquely defined; the same system output gives different DER values under
# different collar / overlap conventions, so no single exact number exists.
FR = 100  # frames per second (10 ms)
N = 6000  # 60 s
ref = {'A': [(0, 2200)], 'B': [(1800, 4000)], 'C': [(4000, 6000)]}
hyp = {'X': [(0, 2015)], 'Y': [(2015, 4020)], 'Z': [(4020, 6000)]}

def active(segs, i):
    return any(s <= i < e for s, e in segs)

ref_frames = [frozenset(k for k, v in ref.items() if active(v, i)) for i in range(N)]
hyp_frames = [frozenset(k for k, v in hyp.items() if active(v, i)) for i in range(N)]
bounds = [b for v in ref.values() for s, e in v for b in (s, e)]

def der(collar_s, skip_overlap):
    cf = collar_s * FR
    best = None
    for perm in itertools.permutations(['A', 'B', 'C']):
        mp = dict(zip(['X', 'Y', 'Z'], perm))
        err = 0
        tot = 0
        for i in range(N):
            r = ref_frames[i]
            if any(abs(i + 0.5 - b) < cf for b in bounds):
                continue
            if skip_overlap and len(r) > 1:
                continue
            h = frozenset(mp[x] for x in hyp_frames[i])
            correct = len(r & h)
            err += max(len(r), len(h)) - correct
            tot += len(r)
        val = err / tot
        if best is None or val < best:
            best = val
    return best

results = {
    'collar=0.00s, overlap scored': der(0.0, False),
    'collar=0.25s, overlap scored': der(0.25, False),
    'collar=0.25s, overlap excluded': der(0.25, True),
}
print('Part 2: identical system output, three standard DER conventions:')
for k, v in results.items():
    print('   %-34s DER = %.4f%%' % (k, 100 * v))
vals = list(results.values())
spread = max(vals) - min(vals)
print('   spread = %.4f%% absolute' % (100 * spread))
assert exact_pass
assert spread > 0.05
print('PROOF: criteria accept arbitrary exact claims, and the benchmark metric is convention-dependent.')
