import math
from collections import Counter
from fractions import Fraction

# ---- Part 1: the declared 'exact_numeric_verifier' is vacuous for FORM-21870 ----
# The catalog statement has no concrete predicate. It is a template sentence, and the
# criteria only say 'zero approximation'. A faithful model of that verifier checks an exact
# rational identity, with nothing tying the claim to NLG from visual events.
def exact_numeric_verifier(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs

trivial = {'problem_id': 'FORM-21870', 'lhs': '1/2', 'rhs': '3/6'}
unrelated = {'problem_id': 'FORM-21870', 'lhs': str(Fraction(1, 2) + Fraction(1, 3)), 'rhs': '5/6'}
print('trivial arithmetic accepted for FORM-21870:', exact_numeric_verifier(trivial))
print('unrelated identity accepted for FORM-21870:', exact_numeric_verifier(unrelated))
assert exact_numeric_verifier(trivial) and exact_numeric_verifier(unrelated)

# ---- Part 2: the actual scientific object (NLG from visual events) is empirical ----
# Any quantitative metric is a reference-dependent, non-exact statistic. A faithful
# smoothed BLEU is used here to show the quality of the 'exact' tier is not defined.
def ngrams(toks, n):
    return Counter(tuple(toks[i:i + n]) for i in range(len(toks) - n + 1))

def bleu(cand, refs, max_n=4):
    c = cand.split()
    rs = [r.split() for r in refs]
    logs = []
    for n in range(1, max_n + 1):
        cn = ngrams(c, n)
        tot = max(sum(cn.values()), 1)
        mx = Counter()
        for r in rs:
            for g, k in ngrams(r, n).items():
                mx[g] = max(mx[g], k)
        match = sum(min(k, mx[g]) for g, k in cn.items())
        if n == 1:
            p = match / tot
        else:
            p = (match + 1) / (tot + 1)
        logs.append(math.log(max(p, 1e-12)))
    rl = min((abs(len(r) - len(c)), len(r)) for r in rs)[1]
    bp = 1.0 if len(c) >= rl else math.exp(1 - rl / len(c))
    return bp * math.exp(sum(logs) / max_n)

ref_A = ['a man throws a red ball to a dog in the park']
ref_B = ['someone tosses a red ball for the dog at the park']  # equally valid description
faithful = 'someone tosses a red ball for the dog at the park'
hallucinated = 'a man throws a red ball to a cat in the park'  # wrong animal: event not depicted

sA = bleu(faithful, ref_A)
sB = bleu(faithful, ref_B)
sH = bleu(hallucinated, ref_A)
print('faithful caption, reference set A: %.3f' % sA)
print('faithful caption, reference set B: %.3f' % sB)
print('hallucinated caption, reference set A: %.3f' % sH)
assert sB > 0.99 and sA < 0.5          # same caption, same event: score swings by reference choice
assert sH > 0.5 and sH > sA            # factually wrong caption outranks the faithful one
print('score swing from reference choice alone: %.3f' % (sB - sA))
print('hallucination minus faithful under ref A: %.3f' % (sH - sA))
print('CONCLUSION: the verifier accepts arbitrary exact identities; the real task metric is empirical and under-specified.')
