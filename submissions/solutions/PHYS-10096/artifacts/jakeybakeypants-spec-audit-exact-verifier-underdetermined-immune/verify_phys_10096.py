from fractions import Fraction as F

# Minimal stand-in for the PHYS-10096 criteria: 'exact algebraic/numeric verification
# with zero approximation'. The spec supplies NO reference constants, observables, data
# set or target, so the only thing an exact verifier can check is internal consistency
# of whatever the submitter asserts.

def exact_numeric_verifier(claim):
    """Zero-tolerance rational check of a self-declared 'immune response law'."""
    N0, tau = F(claim['N0']), F(claim['tau'])
    for t, N in claim['points']:
        t, N = F(t), F(N)
        k = t / tau
        if k.denominator != 1:
            return False
        if N != N0 * 2 ** int(k):  # exact equality, zero approximation
            return False
    return True

def network_check(nodes, edges):
    """Exact handshake-lemma check for a self-declared 'building block network'."""
    deg = {n: 0 for n in nodes}
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    return sum(deg.values()) == 2 * len(edges)

# Two mutually incompatible 'quantitative properties of immune responses'
claim_A = {'N0': 1, 'tau': 6, 'points': [(0, 1), (6, 2), (12, 4), (24, 16)]}
claim_B = {'N0': 1, 'tau': 12, 'points': [(0, 1), (12, 2), (24, 4), (48, 16)]}
# Two incompatible 'basic building blocks' of immune networks
net_A = (['T', 'B', 'APC'], [('T', 'B'), ('T', 'APC')])
net_B = (list('ABCDEFG'), [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'E')])

print('claim A (tau=6h)  passes exact verifier:', exact_numeric_verifier(claim_A))
print('claim B (tau=12h) passes exact verifier:', exact_numeric_verifier(claim_B))
print('net A (3 nodes) passes:', network_check(*net_A))
print('net B (7 nodes) passes:', network_check(*net_B))

# Same law, but a realistic measured value with 1e-7 relative noise -> rejected
noisy = {'N0': 1, 'tau': 6, 'points': [(6, F(20000002, 10000000))]}
print('real-measurement-like value 2.0000002 vs exact 2 passes:', exact_numeric_verifier(noisy))

# Statement contains no numerical target at all
statement = ('What are the quantitative properties of immune responses? '
             'What are the basic building blocks of immune system networks?')
digits = sum(ch.isdigit() for ch in statement)
print('digits/constants in statement:', digits)
print('catalog subfield: Nuclear Physics (source section: Biophysics)')

assert exact_numeric_verifier(claim_A) and exact_numeric_verifier(claim_B)
assert network_check(*net_A) and network_check(*net_B)
assert not exact_numeric_verifier(noisy) and digits == 0
print('RESULT: contradictory answers both pass; noisy empirical data fails; no reference target exists.')
