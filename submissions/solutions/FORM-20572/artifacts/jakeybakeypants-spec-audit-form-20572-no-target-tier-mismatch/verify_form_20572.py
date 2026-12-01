from fractions import Fraction
from itertools import product

# FORM-20572: 'Adaptability of Methods for Processing XML Data using Relational
# Databases - the State of the Art and Open Problems' (2007 survey).
# Catalog: tier1_formal / exact_numeric_verifier, criteria = 'Formal proof (Lean 4 / Coq)
# or exact algebraic/numeric verification with zero approximation'.
# The entry has NO formal target statement, so the criteria cannot bind to the problem.


def literal_verifier(sub):
    """Literal implementation of the catalog criteria. Note: it has no access to any
    problem-specific target, because the spec defines none."""
    if sub['kind'] == 'exact_numeric':
        return Fraction(sub['lhs']) == Fraction(sub['rhs'])
    if sub['kind'] == 'lean':
        t = sub['text']
        return 'theorem' in t and 'sorry' not in t and 'axiom' not in t
    return False


# ---- Exploit 1: vacuous / irrelevant submissions satisfy the criteria ----
vacuous = [
    {'kind': 'exact_numeric', 'lhs': '1/3', 'rhs': '2/6'},
    {'kind': 'lean', 'text': 'theorem t : 1 + 1 = 2 := rfl'},
    {'kind': 'lean', 'text': 'theorem xml_nothing (p : Prop) (h : p) : p := h'},
]
print('Exploit 1: vacuous submissions with zero relation to XML/relational mapping')
for s in vacuous:
    ok = literal_verifier(s)
    print('  accepted =', ok, '|', s)
    assert ok

# ---- Exploit 2: 'adaptability' is an unidentified observable ----
# Hypothetical exact integer costs (lower is better) for three classic XML-to-RDBMS
# mapping families. Every number is exact, so each comparison passes 'zero approximation'.
methods = {
    'edge_table':    {'storage': 100, 'path_joins': 9, 'reconstruct': 3, 'update': 1},
    'inlining':      {'storage': 60,  'path_joins': 2, 'reconstruct': 5, 'update': 8},
    'interval_enc':  {'storage': 80,  'path_joins': 4, 'reconstruct': 2, 'update': 9},
}
metrics = ['storage', 'path_joins', 'reconstruct', 'update']

winners = {}
rankings = set()
for m in metrics:
    order = sorted(methods, key=lambda k: methods[k][m])
    winners[m] = order[0]
    rankings.add(tuple(order))
print('Exploit 2: winner per metric:', winners)
print('  distinct winners:', len(set(winners.values())), ' distinct full rankings:', len(rankings))
assert len(set(winners.values())) >= 3

# Each metric-specific claim 'method X is most adaptable' is exact and verifiable
for m, w in winners.items():
    claim = {'kind': 'exact_numeric',
             'lhs': str(min(methods[k][m] for k in methods)),
             'rhs': str(methods[w][m])}
    assert literal_verifier(claim)
print('  3 mutually contradictory claims about the most adaptable method all pass the verifier')

# ---- Exploit 3: any method can be made the unique winner via scalarisation weights ----
achievable = {}
for w in product(range(4), repeat=4):
    if sum(w) == 0:
        continue
    scores = {k: sum(Fraction(w[i]) * methods[k][metrics[i]] for i in range(4)) for k in methods}
    best = min(scores.values())
    ties = [k for k in scores if scores[k] == best]
    if len(ties) == 1 and ties[0] not in achievable:
        achievable[ties[0]] = w
print('Exploit 3: weight vectors making each method the unique winner:', achievable)
assert set(achievable) == set(methods)

print('RESULT: criteria accept trivial proofs and contradictory exact claims; the problem has no formal target, so tier1_formal/exact_numeric_verifier is mismatched.')
