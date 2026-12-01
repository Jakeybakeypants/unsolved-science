import math
from fractions import Fraction

# Mock of the declared verification: tier1_formal / exact_numeric_verifier,
# 'exact algebraic/numeric verification with zero approximation'.
# The catalog entry supplies NO fixed input, target quantity or theorem,
# so the only thing an exact verifier can do is check self-consistency
# of a submitter-chosen claim against a submitter-chosen input.

STOICH = {  # mol H2 consumed per mol electron acceptor (exact stoichiometry)
    'sulfate_reduction': Fraction(4),   # 4H2 + SO4(2-) + H+ -> HS- + 4H2O
    'methanogenesis': Fraction(4),      # 4H2 + CO2 -> CH4 + 2H2O
    'acetogenesis': Fraction(2),        # 4H2 + 2CO2 -> CH3COOH + 2H2O
}

def mock_exact_verifier(claimed, recomputed):
    return Fraction(claimed) == Fraction(recomputed)

print('== Part 1: exact verifier accepts contradictory claims for the same problem ==')
subs = []
for path in STOICH:
    for n_acc in (Fraction(1, 1000), Fraction(1), Fraction(10**3), Fraction(10**6)):
        claimed = STOICH[path] * n_acc
        ok = mock_exact_verifier(claimed, STOICH[path] * n_acc)
        subs.append((path, n_acc, claimed, ok))
accepted = [s for s in subs if s[3]]
print('submissions tried:', len(subs), ' accepted:', len(accepted))
lo = min(s[2] for s in accepted)
hi = max(s[2] for s in accepted)
print('accepted H2-loss claims span', float(lo), 'to', float(hi), 'mol; ratio', float(hi / lo))
assert len(accepted) == len(subs)
assert hi / lo > 10**6

print('== Part 2: the physical quantity is empirical and unidentifiable from the spec ==')
P, V, T, Z, R = 1.0e7, 5.0e5, 323.0, 1.06, 8.314
n_h2 = P * V / (Z * R * T)
print('illustrative cavern H2 inventory (mol): %.3e' % n_h2)
fracs = []
for k in (1e-4, 1e-3, 1e-2, 1e-1, 1.0):  # assumed first-order biotic loss rate, 1/yr
    f = 1 - math.exp(-k)
    fracs.append(f)
    print('k=%g /yr -> 1-yr H2 loss fraction %.4g (%.3e mol)' % (k, f, f * n_h2))
ratio = max(fracs) / min(fracs)
print('loss fraction spread across plausible rate constants: x%.0f' % ratio)
assert ratio > 1e3

print('== Part 3: tier/verifier mismatch ==')
formal_statements_in_catalog = 0  # statement text is a generic template, no theorem, no input
print('formal theorems / fixed numeric targets given in spec:', formal_statements_in_catalog)
print('source is a review of microbial ecology (empirical); Lean/Coq or zero-approximation')
print('numeric verification cannot adjudicate it. Subfield is also Climate Science.')
assert formal_statements_in_catalog == 0
print('RESULT: spec admits tautological passes and has no identifiable target.')
