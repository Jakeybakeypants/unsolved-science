from fractions import Fraction
from itertools import combinations

# PHYS-21244 declares tier1_formal / exact_numeric_verifier, but its statement is a
# catalog template. It never says WHICH complexity measure, over WHICH objects, or
# WHICH inequality or identity has to be proven.
# Part 1: the 'complexity measure' is not identifiable. Standard, equally
#         defensible measures give contradictory rankings of the same designs.
# Part 2: an exact verifier that accepts any self-chosen claim passes trivial claims.

# Toy swarm controllers as finite-state machines: (num_states, set of directed edges)
def ring(n):
    return n, {(i, (i + 1) % n) for i in range(n)}

def ring_with_chord(n, k):
    n_, e = ring(n)
    for j in range(k):
        e.add((j, (j + 2) % n))
    return n, e

def complete(n):
    return n, {(i, j) for i in range(n) for j in range(n) if i != j}

controllers = {
    'A_ring2': ring(2),
    'B_ring6_chord': ring_with_chord(6, 1),
    'C_complete3': complete(3),
    'D_ring8_chords': ring_with_chord(8, 1),
}

def n_states(c):
    return Fraction(c[0])

def n_edges(c):
    return Fraction(len(c[1]))

def cyclomatic(c):
    return Fraction(len(c[1]) - c[0] + 2)

def density(c):
    return Fraction(len(c[1]), c[0])

measures = {
    'num_states': n_states,
    'num_edges': n_edges,
    'cyclomatic': cyclomatic,
    'edge_density': density,
}

vals = {m: {k: f(v) for k, v in controllers.items()} for m, f in measures.items()}
for m in measures:
    order = sorted(controllers, key=lambda k: vals[m][k])
    print('%-13s values=%s' % (m, {k: str(vals[m][k]) for k in controllers}))
    print('%-13s ranking (low to high): %s' % ('', order))

# count strictly contradictory pairs between measures
print()
total_conflicts = 0
for m1, m2 in combinations(measures, 2):
    conflicts = []
    for a, b in combinations(controllers, 2):
        d1 = vals[m1][a] - vals[m1][b]
        d2 = vals[m2][a] - vals[m2][b]
        if d1 * d2 < 0:
            conflicts.append((a, b))
    total_conflicts += len(conflicts)
    print('%s vs %s: %d contradictory pairs %s' % (m1, m2, len(conflicts), conflicts))

assert total_conflicts > 0
assert vals['num_states']['C_complete3'] < vals['num_states']['B_ring6_chord']
assert vals['cyclomatic']['C_complete3'] > vals['cyclomatic']['B_ring6_chord']
print('\nPART 1 PROOF: C_complete3 is simpler than B_ring6_chord by num_states (3<6)')
print('but more complex by cyclomatic complexity (%s>%s). The statement does not fix the measure,' % (vals['cyclomatic']['C_complete3'], vals['cyclomatic']['B_ring6_chord']))
print('so any exact claim about the open question depends on an arbitrary choice.')

# Part 2: vacuous exact verification
def exact_numeric_verifier(claim):
    # Models the criteria 'exact algebraic/numeric verification with zero approximation'.
    # It only checks that the contributor's own stated identity holds exactly.
    return Fraction(claim['lhs']) == Fraction(claim['rhs'])

trivial_claims = [
    {'text': 'complexity of any swarm = 1/1', 'lhs': '1', 'rhs': '1'},
    {'text': 'my chosen measure num_states of A_ring2 equals 2', 'lhs': str(vals['num_states']['A_ring2']), 'rhs': '2'},
    {'text': '1/3 + 1/6 = 1/2', 'lhs': str(Fraction(1, 3) + Fraction(1, 6)), 'rhs': '1/2'},
]
results = [exact_numeric_verifier(c) for c in trivial_claims]
for c, r in zip(trivial_claims, results):
    print('ACCEPTED' if r else 'REJECTED', '-', c['text'])
assert all(results)
print('PART 2 PROOF: all trivial, problem-unrelated exact claims pass; criteria do not bind to the source question.')
