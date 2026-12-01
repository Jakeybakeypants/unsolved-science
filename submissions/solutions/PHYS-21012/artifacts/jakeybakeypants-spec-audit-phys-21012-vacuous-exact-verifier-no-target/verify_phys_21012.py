from fractions import Fraction

# Spec-literal model of PHYS-21012: tier1_formal / exact_numeric_verifier.
# Criteria: 'exact algebraic/numeric verification with zero approximation'.
# The catalog names no target quantity, no reference value and no claim schema,
# so the only checkable content is internal consistency of a submitted claim.

def exact_verify(claim):
    lhs = Fraction(claim['lhs'])
    rhs = Fraction(claim['rhs'])
    return lhs == rhs

# 1. Trivial tautology passes as an 'exact verification' of a nuclear-physics problem.
trivial = {'lhs': '1', 'rhs': '1', 'label': 'nuclear physics open problem solved'}

# 2. Two mutually contradictory physical claims (proton charge radius, fm)
#    both pass because nothing ties the numbers to the source paper or to data.
claim_a = {'lhs': '0.84087', 'rhs': '84087/100000', 'label': 'r_p = 0.84087 fm'}
claim_b = {'lhs': '0.8751', 'rhs': '8751/10000', 'label': 'r_p = 0.8751 fm'}

# 3. Self-chosen constants: a 'derived' value defined from itself.
circular = {'lhs': str(Fraction(3, 7) * 7), 'rhs': '3', 'label': 'derived constant'}

results = {}
for name, c in [('trivial', trivial), ('claim_a', claim_a), ('claim_b', claim_b), ('circular', circular)]:
    results[name] = exact_verify(c)
    print(name, c['label'], '-> accepted' if results[name] else '-> rejected')

assert all(results.values())
print('Contradictory claims both accepted:', results['claim_a'] and results['claim_b'])

# 4. 'Zero approximation' is implementation dependent: float vs Fraction disagree.
float_ok = (0.1 + 0.2 == 0.3)
frac_ok = (Fraction('0.1') + Fraction('0.2') == Fraction('0.3'))
print('float 0.1+0.2==0.3:', float_ok, '| Fraction:', frac_ok)
assert (not float_ok) and frac_ok

# 5. Fraction cannot represent irrational physical constants exactly, so any real
#    nuclear-physics quantity (e.g. sqrt(2) scale factors) is forced into rational stand-ins.
r = Fraction(14142135623730951, 10**16)
print('rational stand-in squared == 2 exactly:', r * r == 2)
assert r * r != 2
print('PROOF: verifier accepts vacuous and contradictory claims; no target is identifiable.')
