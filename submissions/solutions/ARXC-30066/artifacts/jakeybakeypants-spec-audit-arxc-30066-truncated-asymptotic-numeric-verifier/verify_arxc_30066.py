import math

# ---- 1. Statement truncation / missing problem definition ----
statement = ("The authors recently gave an $n^{O(\\log\\log n)}$ time membership query algorithm for properly "
             "learning decision trees under the uniform distribution (Blanc et al., 2021). The previous fastest "
             "algorithm for this problem ran in $n^{O(\\log n)}$ time, a consequence of Ehrenfeucht and Haussler "
             "(1989)'s classic algorithm for the distribution-free setting. In this...")
print('statement length:', len(statement), '| ends with ellipsis:', statement.endswith('...'))
terms = ['size', 'depth', 'epsilon', 'error', 'accuracy', 'confidence', 'delta', 'poly(', 'polynomial', 'tree size', 'parameter']
for t in terms:
    print('  mentions %-12r: %s' % (t, t.lower() in statement.lower()))
print('=> the target ( "polynomial time" in WHICH parameters: n, s, 1/eps? ) is never stated.')

# ---- 2. Asymptotic claim cannot be certified by 'exact numeric' checking ----
print('\nExponent of n for n^{log log n} vs n^{log n} at realistic input sizes:')
for e in [4, 8, 16, 32, 64, 1024]:
    n_bits = e  # n = 2^e
    print('  n=2^%-5d  loglog n = %6.2f   log n = %5d' % (e, math.log2(n_bits), n_bits))
print('  For all n < 2^64 the n^{O(loglog n)} exponent is <= 6: finite numeric tests cannot tell it from a constant-degree polynomial.')

# ---- 3. A trivial 'exact, zero-approximation' proper learner that passes any finite check ----
n = 6
N = 1 << n
FULL = (1 << N) - 1
var = []
for i in range(n):
    t = 0
    for x in range(N):
        if (x >> i) & 1:
            t |= 1 << x
    var.append(t)

def node(i, L, R):
    return ((~var[i] & FULL) & L) | (var[i] & R)

lvl = {0, FULL}
for depth in range(2):
    new = set(lvl)
    for i in range(n):
        for a in lvl:
            for b in lvl:
                new.add(node(i, a, b))
    lvl = new
print('\nDistinct functions of depth<=2 decision trees on n=%d vars: %d' % (n, len(lvl)))

queries_used = 0
def learn(oracle):
    global queries_used
    table = 0
    for x in range(N):          # exhaustive membership queries: 2^n of them
        queries_used += 1
        if oracle(x):
            table |= 1 << x
    return table if table in lvl else None   # proper output: a depth<=2 tree

ok = 0
for f in lvl:
    queries_used = 0
    h = learn(lambda x, f=f: (f >> x) & 1)
    ok += (h == f)
print('exact recovery (zero error, all inputs): %d/%d, queries per run = %d = 2^n' % (ok, len(lvl), queries_used))
print('This passes any finite exact check yet is exponential-time (2^n) and says nothing about polynomial-time learning.')
assert ok == len(lvl)
