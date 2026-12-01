import json, math

spec = {
    'title': 'NLS ground states on metric trees: existence results and open questions',
    'statement': 'Peer-reviewed open frontier (2020, 35 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Statement contains no concrete claim: look for any mathematical object/inequality/parameter.
math_markers = ['NLS', 'tree', 'ground state', 'mass', 'energy', 'exponent', 'p <', 'p >', 'H^1', 'L^2', 'minimi', 'infimum', 'exists', 'for all']
stmt = spec['statement']
found = [m for m in math_markers if m.lower() in stmt.lower()]
print('Math markers in statement body:', found)
print('Statement mentions NLS/tree/ground state at all:', any(k in stmt for k in ['NLS', 'tree', 'ground']))

# 2. Verifier contract is a pure disjunction with no target theorem.
crit = spec['criteria'].lower()
print('Criteria names a theorem/quantity/threshold:', any(k in crit for k in ['theorem', 'prove that', 'value', 'threshold', 'exponent', 'mass']))
print('Criteria accepts any formal proof OR any exact numeric check:', 'or' in crit and 'formal proof' in crit)

# 3. Demonstrate a vacuous exact-numeric 'verification' with zero approximation that passes.
# Metric-tree NLS: on a single half-line (the simplest tree) with cubic NLS (p=3),
# E(u)=1/2||u'||^2 - 1/4||u||_4^4, u(x)=sqrt(2)*sech... Here we exactly check an
# unrelated identity with Fractions, which an 'exact numeric verifier' cannot reject.
from fractions import Fraction
lhs = sum(Fraction(1, k * (k + 1)) for k in range(1, 1001))
rhs = Fraction(1000, 1001)
print('Unrelated exact identity (telescoping sum) verified with zero error:', lhs == rhs)

# 4. Concretely, a different tree/nonlinearity changes the answer, so the problem is not identifiable.
# Cubic NLS on the real line: ground state at mass mu has energy -mu^3/24 (exact scaling).
# On a star graph with N half-lines (N>=3) no ground state exists at the same mass (infimum not attained),
# while on the line it exists. Existence depends on topology, which the spec never fixes.
def line_energy(mu):
    return -mu ** 3 / 24.0

def star_inf_energy(mu, N):
    # infimum equals the line (soliton) value with the soliton on a pair of edges; not attained for N>=3
    return line_energy(mu)

for N in (1, 2, 3, 5):
    print('star N=%d inf E at mu=1: %.6f ; attained: %s' % (N, star_inf_energy(1.0, N), N == 2))

ambig = len({(p, t) for p in (3, 5) for t in ('line', 'star3', 'binary_tree')})
print('Distinct (nonlinearity, tree) instances consistent with the spec:', ambig)
assert ambig > 1 and not found
print('RESULT: spec fixes no tree, nonlinearity, mass, or target statement; verifier is vacuous.')
