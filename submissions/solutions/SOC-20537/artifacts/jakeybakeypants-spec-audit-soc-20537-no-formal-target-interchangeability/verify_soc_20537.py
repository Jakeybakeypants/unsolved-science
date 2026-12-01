from fractions import Fraction
import itertools

# SOC-20537 is a qualitative business-management paper (semantic conflicts in product
# definition systems). Its catalog entry is tier1_formal / exact_numeric_verifier, but it
# defines no formal object: no product model, no 'semantic conflict' measure, no target value.
# Toy formalization: 6 parts with a 1-D tolerance, where interchangeable means |i-j| <= 1.
# This relation is reflexive and symmetric but NOT transitive, so no partition-based product
# definition system can encode it perfectly. That is the paper's impossibility claim.

N = 6
adj = lambda i, j: abs(i - j) <= 1

def partitions(n):
    def rec(i, blocks):
        if i == n:
            yield [tuple(b) for b in blocks]
            return
        for b in blocks:
            b.append(i)
            yield from rec(i + 1, blocks)
            b.pop()
        blocks.append([i])
        yield from rec(i + 1, blocks)
        blocks.pop()
    yield from rec(0, [])

def disagreements(part):
    blk = {}
    for k, b in enumerate(part):
        for x in b:
            blk[x] = k
    per = [0] * N
    for i in range(N):
        for j in range(N):
            if i != j and (blk[i] == blk[j]) != adj(i, j):
                per[i] += 1
    return per

# Three equally defensible 'semantic conflict' metrics
metrics = {
    'A_total_conflicting_pairs': lambda per: Fraction(sum(per), 2),
    'B_parts_with_any_conflict': lambda per: Fraction(sum(1 for p in per if p)),
    'C_worst_part_conflicts': lambda per: Fraction(max(per)),
}

allp = list(partitions(N))
print('number of candidate product-definition partitions:', len(allp))
opt = {}
for name, f in metrics.items():
    scored = [(f(disagreements(p)), p) for p in allp]
    m = min(s for s, _ in scored)
    arg = [p for s, p in scored if s == m]
    opt[name] = (m, arg)
    print(name, 'exact minimum =', m, '| #optimal systems =', len(arg), '| e.g.', arg[0])

mins = {k: v[0] for k, v in opt.items()}
assert len(set(mins.values())) > 1, 'metrics should disagree on the exact optimum'
argsets = [set(map(lambda p: tuple(sorted(p)), v[1])) for v in opt.values()]
print('optimal sets identical across metrics?', all(a == argsets[0] for a in argsets))
print('=> the exact answer to "how imperfect must any system be" depends entirely on an unstated metric')

# The verifier as specified (exact, zero approximation) has no reference target, so it can
# only check self-consistency of a payload against whatever metric the payload names.
def spec_verifier(payload):
    f = metrics[payload['metric']]
    best = min(f(disagreements(p)) for p in allp)
    return Fraction(payload['claimed_minimum']) == best

claims = [{'metric': k, 'claimed_minimum': str(v)} for k, v in mins.items()]
for c in claims:
    print('payload', c, '-> verifier ACCEPTS' if spec_verifier(c) else '-> rejects')
assert all(spec_verifier(c) for c in claims)

# Trivial payload: 'exact numeric verification' of a tautology also passes, and nothing ties it to the problem.
trivial = Fraction(1, 3) + Fraction(2, 3) == 1
print('tautology 1/3+2/3==1 exact-verifies:', trivial)
print('RESULT: several mutually different "exact" answers pass; none is tied to SOC-20537. Spec is unidentifiable.')
