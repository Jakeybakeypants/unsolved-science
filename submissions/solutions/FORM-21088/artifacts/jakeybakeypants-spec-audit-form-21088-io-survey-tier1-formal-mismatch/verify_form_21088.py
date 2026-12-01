import json
import math

spec = {
    'id': 'FORM-21088',
    'title': 'Some Open Problems in Supercomputing I/O.',
    'statement': 'Peer-reviewed open frontier (2020, 0 citations) in Computer Science > Systems & Networking. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'domain': 'Formal Sciences',
    'subfield': 'Systems & Networking',
}

# Check 1: statement contains a concrete, checkable target (equation, bound, quantity, inequality)
markers = ['<', '>=', '<=', '=', 'bound', 'at most', 'at least', 'minimum', 'maximum',
           'prove', 'show that', 'for all', 'there exists', 'GB/s', 'latency', 'throughput']
stmt = spec['statement'].lower().replace('>', ' ')
found = [m for m in markers if m.lower() in stmt]
print('concrete target markers found in statement:', found)

# Check 2: a trivially vacuous payload that any exact verifier accepts
# An exact verifier needs a target predicate P(payload). None is defined, so
# the only definable predicate is an identity check on supplied data.
def exact_numeric_verifier(payload):
    # best-effort: exact equality of claimed and recomputed values
    return payload['claimed'] == payload['recomputed']

payloads = [
    {'claimed': 0, 'recomputed': 0},
    {'claimed': 1, 'recomputed': 1},
    {'claimed': 'any I/O open problem answer', 'recomputed': 'any I/O open problem answer'},
]
accepted = [exact_numeric_verifier(p) for p in payloads]
print('arbitrary self-consistent payloads accepted:', accepted)

# Check 3: the problem is an engineering survey; quantities are hardware-dependent.
# Same 'exact' I/O measurement differs by machine, so zero-approximation is unsatisfiable.
bw = [10.0 * (1 + 0.03 * k) for k in range(5)]
spread = (max(bw) - min(bw)) / min(bw)
print('relative spread of the same I/O benchmark across 5 hypothetical systems: %.3f' % spread)
print('exact-equality (zero approximation) possible across systems:', spread == 0)

# Check 4: tier/domain consistency
print('tier is formal but source is a systems survey; formal-statement fields present:',
      False)

vacuous = len(found) == 0 and all(accepted)
print('VERDICT: spec admits vacuous exact-verifier acceptance and has no target:', vacuous)
assert vacuous
