from fractions import Fraction

# FORM-21236 spec (verification block copied from the catalog)
SPEC = {
    'title': 'On some open problems in monotonic and conservative learning',
    'statement': 'Peer-reviewed open frontier (2009, 0 citations) ... Ready for anti-loophole formalization',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'verifier_repo': 'verifiers/pending/form-21236',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Toy model of the problem family: Gold-style learning from text.
# Target class C = {L_k = {0..k-1} : k >= 1} (infinite family).
# A hypothesis is an index h meaning L_h. Claim: learner is conservative,
# monotonic and identifies every L_k in the limit.

def honest_learner(prefix):
    return max(prefix) + 1

N = 60  # size of the finite instance a numeric verifier can enumerate

def overfit_learner(prefix):
    # hard-codes the finite test range: caps its hypothesis at N
    return min(max(prefix) + 1, N)

def texts_for(k):
    base = list(range(k))
    asc = base + base[::-1] + [0] * 3
    desc = base[::-1] + base + [k - 1] * 3
    rot = base[k // 2:] + base[:k // 2] + base + [k - 1] * 3
    return [asc, desc, rot]

def check(learner, k):
    ok = True
    for t in texts_for(k):
        hyps = []
        for i in range(1, len(t) + 1):
            hyps.append(learner(t[:i]))
        for i in range(1, len(t)):
            if hyps[i] != hyps[i - 1]:
                # conservative: change only if old hypothesis inconsistent with data
                if max(t[:i + 1]) < hyps[i - 1]:
                    ok = False
                # monotonic: L_new must contain L_old
                if hyps[i] < hyps[i - 1]:
                    ok = False
        # identification in the limit: final hypothesis equals k
        if hyps[-1] != k or hyps[-1] != hyps[-4]:
            ok = False
    return ok

def bounded_exact_verifier(learner, N_check):
    # exact integer/Fraction arithmetic, zero approximation, but finite
    score = Fraction(0)
    for k in range(1, N_check + 1):
        if check(learner, k):
            score += Fraction(1, N_check)
    return score

print('adapter =', SPEC['adapter'], '| tier =', SPEC['tier'])
print('verifier_repo =', SPEC['verifier_repo'], '(pending: no verifier exists)')
print('statement names a concrete problem?', 'open problem' in SPEC['statement'].lower() and 'Problem' in SPEC['statement'])

s_h = bounded_exact_verifier(honest_learner, N)
s_o = bounded_exact_verifier(overfit_learner, N)
print('bounded exact score honest  (k<=%d):' % N, s_h)
print('bounded exact score overfit (k<=%d):' % N, s_o)
assert s_h == 1 and s_o == 1

# Same exact check slightly outside the enumerated range
bad = [k for k in range(N + 1, N + 6) if not check(overfit_learner, k)]
good = [k for k in range(N + 1, N + 6) if check(honest_learner, k)]
print('overfit learner fails on k in', bad)
print('honest learner passes on k in', good)
assert bad == list(range(N + 1, N + 6))
assert good == list(range(N + 1, N + 6))
print('RESULT: a hard-coded learner gets a perfect zero-approximation score')
print('from any finite exact-numeric check but is wrong on the infinite class.')
print('Open problems on monotonic/conservative learnability are universally')
print('quantified over infinite classes of recursive languages, so the')
print('exact_numeric_verifier adapter cannot certify them, and the catalog')
print('entry states no concrete instance, bound or acceptance predicate.')
