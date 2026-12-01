from fractions import Fraction

# PHYS-20496 is a policy/review paper on the global nitrogen cycle (Ambio 2021).
# The catalog pairs it with tier1_formal + exact_numeric_verifier, whose criteria
# demand 'zero approximation'. No theorem or exact target is stated, so any
# self-consistent bookkeeping identity can satisfy such a verifier.

def exact_verify(sources, sinks, storage):
    # a plausible 'exact, zero approximation' check: a mass balance in rationals
    return sum(sources, Fraction(0)) == sum(sinks, Fraction(0)) + storage

def gamed_budget(sources, sinks):
    # the contributor picks 'storage' as the residual, so the check is a tautology
    return sum(sources, Fraction(0)) - sum(sinks, Fraction(0))

# Two published, mutually incompatible planetary-boundary values for
# anthropogenic N fixation (Tg N/yr): 62 (Rockstrom 2009 style) vs 35 (Steffen 2015 style)
budget_a = ([Fraction(62), Fraction(100)], [Fraction(90)])
budget_b = ([Fraction(35), Fraction(100)], [Fraction(90)])
budget_c = ([Fraction(10**6), Fraction(7, 3)], [Fraction(1, 7)])  # physically absurd

results = []
for name, (src, snk) in [('A_62', budget_a), ('B_35', budget_b), ('C_absurd', budget_c)]:
    st = gamed_budget(src, snk)
    ok = exact_verify(src, snk, st)
    results.append(ok)
    print(name, 'storage residual =', st, 'exact_verify passes:', ok)

assert all(results)
print('Contradictory and absurd budgets ALL pass: verifier cannot discriminate.')

# 'Zero approximation' is also incompatible with empirical flux data in floats:
print('float 0.1+0.2 == 0.3 ?', 0.1 + 0.2 == 0.3)
print('Fraction check           ', Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))
print('Measured N fluxes carry +-20-50% uncertainty, so an exact-equality criterion is either vacuous (tautology above) or unsatisfiable (float data).')
