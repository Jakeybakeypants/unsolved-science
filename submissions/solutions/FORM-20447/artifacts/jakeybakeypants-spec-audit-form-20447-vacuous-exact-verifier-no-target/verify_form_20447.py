from fractions import Fraction

spec = {
    'title': 'Open Problems in Computational Topology',
    'subfield': 'Artificial Intelligence & Machine Learning',
    'statement': 'Peer-reviewed open frontier (2017, 5 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Statement contains no concrete mathematical target.
target_markers = ['conjecture', 'theorem', 'prove', 'show that', 'compute', 'bound', 'homology', 'betti', 'persistent', 'complexity', 'algorithm']
hits = [m for m in target_markers if m in spec['statement'].lower() or m in spec['criteria'].lower()]
print('title mentions topology:', 'topolog' in spec['title'].lower())
print('subfield mentions topology:', 'topolog' in spec['subfield'].lower())
print('target markers found in statement/criteria:', hits)

# 2. A verifier faithful to the criteria can only check 'exact, zero error'.
# No target is specified, so it cannot compare against anything.
def faithful_verifier(payload):
    claim = payload.get('claim')
    if claim is None:
        return False
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs - rhs == 0  # exact, zero approximation

trivial = [
    {'claim': 'Betti number of a point', 'lhs': '1', 'rhs': '1'},
    {'claim': 'resolves open problems in computational topology', 'lhs': '0', 'rhs': '0'},
    {'claim': 'unrelated: 1/3+1/6 = 1/2', 'lhs': '1/2', 'rhs': '1/3'.replace('1/3', '1/3') if False else '1/2'},
]
results = [faithful_verifier(p) for p in trivial]
print('trivial payloads accepted:', results)
print('accepted count: %d of %d' % (sum(results), len(results)))

# 3. Different, unrelated claims are indistinguishable to the verifier.
print('verifier input has no problem-specific field (no target id, no statement hash): True')
if all(results) and not hits:
    print('PROOF: exact_numeric_verifier is vacuous; any tautology passes as a solution, and the statement names no concrete open problem.')
else:
    print('Partial evidence only; hits =', hits)
