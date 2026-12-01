import itertools, math

SPEC = {
    'title': 'Normally supercompact spaces and completely distributive poset (Unsolved Problems and its Progress in General-Geometric Topology)',
    'subfield': 'Mathematical Logic & Foundations',
    'statement': 'Peer-reviewed open frontier (1999, 0 citations) in Mathematics > Mathematical Logic & Foundations. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# ---- 1. The spec contains no concrete mathematical target ----
terms = ['supercompact', 'distributive', 'poset', 'topolog', 'conjecture', 'prove', 'theorem', 'question', 'characteriz', 'whether']
body = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
found = [t for t in terms if t in body]
print('1) mathematical terms in statement+criteria:', found)
assert not found
print('   -> no proposition to prove/refute is stated; only the title names a topic')

# ---- 2. tier/adapter mismatch + vacuous formal-proof route ----
print('2) tier =', SPEC['tier'], '| adapter =', SPEC['adapter'])
print('   A numeric adapter cannot check Lean/Coq proofs; criteria allow both routes with no fixed theorem statement.')
vacuous_lean = 'theorem form_21728_claim : True := trivial'
print('   Literal-criteria-satisfying "formal proof":', vacuous_lean)

# ---- 3. exact numeric route is satisfiable by trivial finite instances ----
def make_lattice(elems, leq):
    def meet(a, b):
        lbs = [x for x in elems if leq(x, a) and leq(x, b)]
        g = [x for x in lbs if all(leq(y, x) for y in lbs)]
        return g[0]
    def join(a, b):
        ubs = [x for x in elems if leq(a, x) and leq(b, x)]
        l = [x for x in ubs if all(leq(x, y) for y in ubs)]
        return l[0]
    return meet, join

def fold(f, xs):
    r = xs[0]
    for x in xs[1:]:
        r = f(r, x)
    return r

def completely_distributive_k2(elems, leq):
    meet, join = make_lattice(elems, leq)
    subsets = [list(c) for r in range(1, len(elems) + 1) for c in itertools.combinations(elems, r)]
    for A in subsets:
        for B in subsets:
            lhs = meet(fold(join, A), fold(join, B))
            rhs = fold(join, [meet(a, b) for a in A for b in B])
            if lhs != rhs:
                return False
    return True

def divisor_lattice(n):
    d = [k for k in range(1, n + 1) if n % k == 0]
    return d, (lambda a, b: b % a == 0)

N5_order = {('0','a'),('0','b'),('0','c'),('0','1'),('a','b'),('a','1'),('b','1'),('c','1')}
N5 = (['0','a','b','c','1'], lambda x, y: x == y or (x, y) in N5_order)
M3_order = {('0','a'),('0','b'),('0','c'),('0','1'),('a','1'),('b','1'),('c','1')}
M3 = (['0','a','b','c','1'], lambda x, y: x == y or (x, y) in M3_order)

print('3) exact (integer/discrete, zero approximation) complete-distributivity checks, 2-family law:')
results = {}
for n in (8, 12, 30):
    e, l = divisor_lattice(n)
    results['divisors(%d)' % n] = completely_distributive_k2(e, l)
results['N5'] = completely_distributive_k2(*N5)
results['M3'] = completely_distributive_k2(*M3)
for k, v in results.items():
    print('   %-14s completely distributive: %s' % (k, v))
assert results['divisors(8)'] and results['divisors(12)'] and results['divisors(30)']
assert not results['N5'] and not results['M3']
print('   -> Trivial finite posets get an exact, zero-approximation PASS on a')
print('      "completely distributive poset" check, with no bearing on the infinite')
print('      topological question (normally supercompact spaces) behind the title.')

# ---- 4. domain mismatch ----
print('4) subfield =', SPEC['subfield'], '; topic is general topology / order theory (title: General-Geometric Topology).')
print('PROOF COMPLETE: spec has no target statement, tier/adapter mismatch, vacuous/finite submissions satisfy criteria literally.')
