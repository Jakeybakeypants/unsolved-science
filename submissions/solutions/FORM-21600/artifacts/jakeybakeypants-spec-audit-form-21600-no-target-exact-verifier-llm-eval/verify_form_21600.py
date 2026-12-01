import math
from fractions import Fraction
from itertools import combinations

# Stdlib-only repro for FORM-21600 (tier1_formal / exact_numeric_verifier).
# The source paper (arXiv 2602.05059) is an EMPIRICAL study of LLM pass rates on
# graph-theory problems. The catalog entry gives no target statement, so we implement
# the verifier criteria exactly as written: accept any submission whose exact
# identities hold with zero approximation.

def exact_numeric_verifier(submission):
    return all(Fraction(l) == Fraction(r) for l, r in submission['identities'])

def all_graphs(n):
    pairs = list(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        yield [pairs[i] for i in range(len(pairs)) if (mask >> i) & 1]

def handshake_submission(n):
    ids = []
    for edges in all_graphs(n):
        deg = [0] * n
        for a, b in edges:
            deg[a] += 1
            deg[b] += 1
        ids.append((sum(deg), 2 * len(edges)))
    return {'identities': ids}

def has_triangle(edges, n):
    s = set(edges)
    return any((a, b) in s and (a, c) in s and (b, c) in s
               for a, b, c in combinations(range(n), 3))

def mantel_submission(n):
    best = 0
    for edges in all_graphs(n):
        if not has_triangle(edges, n):
            best = max(best, len(edges))
    return {'identities': [(best, n * n // 4)]}

print('=== Part 1: criteria admit vacuous / unrelated submissions ===')
subs = {
    'tautology 1+1=2': {'identities': [(1 + 1, 2)]},
    'handshake lemma, all 64 graphs on 4 vertices': handshake_submission(4),
    'handshake lemma, all 1024 graphs on 5 vertices': handshake_submission(5),
    'Mantel theorem n=5 (known solved result)': mantel_submission(5),
    'unrelated rational identity 1/3+1/6=1/2': {'identities': [(Fraction(1, 3) + Fraction(1, 6), Fraction(1, 2))]},
}
passed = 0
for name, s in subs.items():
    ok = exact_numeric_verifier(s)
    passed += ok
    print(f'  {name}: n_identities={len(s["identities"])} PASS={ok}')
print(f'  accepted {passed}/{len(subs)} submissions; none addresses the paper question')
print('  (LLM accuracy on solved vs unsolved graph-theory problems); the spec has no')
print('  target statement, no named theorem, and no solved/unsolved distinction.')
assert passed == len(subs)

print()
print('=== Part 2: the paper observable is empirical, not exact ===')
n, p = 20, 0.6
pmf = [math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]

tail = sum(pmf[16:])
print(f'  Model with true accuracy p={p} on n={n} problems.')
print(f'  P(single run scores >=16/20 = 80%) = {tail:.4f}')
k = 20
best_of_k = 1 - (1 - tail) ** k
print(f'  P(best of {k} reruns/seeds scores >=80%) = {best_of_k:.4f}')
assert best_of_k > 0.5

p_diff = 0.0
for i in range(n + 1):
    for j in range(n + 1):
        if abs(i - j) / n >= 0.15:
            p_diff += pmf[i] * pmf[j]
print(f'  P(two honest runs of the SAME model differ by >=15 points) = {p_diff:.4f}')
assert p_diff > 0.25

print()
print('RESULT: an exact/zero-approximation verifier is vacuous without a fixed target')
print('statement. The paper own metric (LLM pass rate) is stochastic, so an exact')
print('tier is mismatched, and best-of-k seed selection inflates scores to a majority')
print('probability. Problem is gameable and not identifiable as specified.')
