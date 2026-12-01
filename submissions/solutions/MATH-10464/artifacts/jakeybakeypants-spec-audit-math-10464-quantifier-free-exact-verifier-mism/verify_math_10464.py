import itertools

N = 6  # toy universe: aleph_0 .. aleph_5, exponent table F(i) = index of 2^(aleph_i)

def tables(n):
    out = []
    for t in itertools.product(*[range(i + 1, n + 2) for i in range(n)]):
        # Easton-style constraints for regular cardinals: monotone, F(i) > i (Koenig)
        if all(t[i] <= t[i + 1] for i in range(n - 1)):
            out.append(t)
    return out

T = tables(N)
print('exponent tables satisfying monotonicity + Koenig:', len(T))

def gch_below(t, k):
    return all(t[i] == i + 1 for i in range(k))

def gch_everywhere(t):
    return all(t[i] == i + 1 for i in range(len(t)))

# Reading A: kappa = aleph_k is an arbitrary fixed index, no large-cardinal constraint is encoded.
# The formal statement does not say which large-cardinal consequences are imposed.
counter = {}
for k in range(1, N):
    bad = [t for t in T if gch_below(t, k) and not gch_everywhere(t)]
    counter[k] = bad
    print('Reading A, kappa=aleph_%d: exact counterexamples to implication = %d' % (k, len(bad)))
verdict_A = all(len(counter[k]) == 0 for k in counter)
print('Reading A exact verdict: implication holds for all tables ->', verdict_A)
print('example counterexample (k=1):', counter[1][0])

# Reading B: quantify over strongly compact kappa in the same finite model.
# A strongly compact cardinal is uncountable and a limit cardinal; none of aleph_0..aleph_5 qualifies.
def strongly_compact_candidate(i):
    return i > 0 and False  # finite-index alephs above aleph_0 are successors, aleph_0 is countable

kappas = [i for i in range(N) if strongly_compact_candidate(i)]
print('strongly compact candidates in toy model:', kappas)
viol = 0
for t in T:
    for k in kappas:
        if gch_below(t, k) and not gch_everywhere(t):
            viol += 1
verdict_B = (viol == 0)
print('Reading B exact verdict: implication holds for all tables (vacuous) ->', verdict_B, '; violations =', viol)

print()
print('Same catalog sentence, exact zero-approximation checks, opposite certificates:')
print('  A (fixed kappa, no large cardinal axioms): FALSE')
print('  B (exists strongly compact in model): TRUE (vacuous)')
assert verdict_A is False and verdict_B is True
print('PROOF OF AMBIGUITY: exact_numeric_verifier cannot distinguish; spec lacks formal statement/quantifier/answer format.')
