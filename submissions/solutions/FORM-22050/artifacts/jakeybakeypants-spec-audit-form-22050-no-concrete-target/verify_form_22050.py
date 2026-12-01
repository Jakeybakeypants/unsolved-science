import json
import math

# Catalog record for FORM-22050 (fields copied verbatim from the spec).
spec = {
    'title': 'Triangular bases in quantum cluster algebras and monoidal categorification conjectures',
    'statement': 'Peer-reviewed open frontier (2017, 139 citations) in Mathematics \u203a Algebra. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Does the statement contain any concrete mathematical object or claim?
math_markers = ['quantum cluster', 'conjecture', 'basis', 'algebra of type', 'rank', 'seed', 'mutation', 'dimension', 'theorem', 'for all', 'there exists', 'if and only if']
stmt = spec['statement'].lower()
hits = [m for m in math_markers if m in stmt]
print('math markers in statement:', hits, 'count =', len(hits))
# The word 'Algebra' appears only as a catalog breadcrumb.
print('statement length:', len(spec['statement']))

# 2. Does the statement name a target the verifier could check?
title_markers = ['conjecture', 'basis', 'cluster']
print('title names conjectures but statement states none:',
      all(m in spec['title'].lower() for m in ['conjectures'] if False) or ('conjectures' in spec['title'].lower() and 'conjecture' not in stmt))

# 3. Verifier-input contract: what does a 'valid' payload look like?
# The criteria give no schema, so any payload is equally (un)checkable.
def verdict_by_spec(payload):
    # Only unambiguous requirement in criteria: 'zero approximation'.
    # A verifier with no target can only test self-consistency of the payload.
    def exact(x):
        return isinstance(x, int) or (isinstance(x, str))
    return all(exact(v) for v in payload.values())

# Trivially true exact identity unrelated to cluster algebras / quantum bases.
trivial = {'claim': '1+1=2', 'lhs': 2, 'rhs': 2}
# A different, unrelated 'exact numeric' claim also passes.
unrelated = {'claim': 'q-binomial [4 choose 2]_q at q=1 equals 6', 'value': math.comb(4, 2)}
# Even a false statement about the actual problem passes the only stated rule.
false_claim = {'claim': 'triangular basis equals dual canonical basis in every type', 'value': 'asserted'}
for name, p in [('trivial', trivial), ('unrelated', unrelated), ('false_claim', false_claim)]:
    print(name, '-> passes only stated criterion (zero approximation):', verdict_by_spec(p))

# 4. Tier/adapter mismatch: tier1_formal (Lean/Coq proofs) vs exact_numeric_verifier.
# The conjectures concern infinite families (all quantum cluster algebras), so no
# finite numeric check can establish them: finite checks give a fixed finite set.
checked_ranks = list(range(1, 11))
print('finite ranks checkable numerically:', len(checked_ranks), 'vs infinitely many cluster algebras')
print('verifier_repo is pending placeholder: verifiers/pending/form-22050')

assert len(hits) == 0
assert all(verdict_by_spec(p) for p in (trivial, unrelated, false_claim))
print('PROOF: no concrete target; arbitrary exact payloads satisfy the criteria.')
