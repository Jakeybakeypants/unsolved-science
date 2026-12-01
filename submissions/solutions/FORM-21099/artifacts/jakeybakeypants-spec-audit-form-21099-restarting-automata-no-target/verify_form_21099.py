import math

# FORM-21099: statement is a generic template; title is a survey ('25 Years of
# Restarting Automata: Lots of Results and Open Problems').
# Tier1_formal + exact_numeric_verifier demands a Lean/Coq proof or exact
# numeric check, but no concrete claim exists to verify. Any trivially true
# exact check satisfies 'zero approximation' vacuously.

from fractions import Fraction

statement = ("Peer-reviewed open frontier (2020, 0 citations) in Computer Science "
             "\u203a Algorithms & Theory of Computation. Ready for anti-loophole "
             "formalization, benchmarking, or verifiable breakthroughs.")
criteria = ("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR.")

# 1. Statement contains no concrete mathematical object.
concrete_markers = ['automaton', 'automata', 'language', 'class', 'inclusion',
                    'decidab', 'complexity', 'hierarchy', 'prove', 'conjecture',
                    'theorem', 'determinis']
found = [m for m in concrete_markers if m in statement.lower()]
print('concrete markers in statement:', found)
assert found == []

# 2. A vacuous exact 'verification' passes the criteria: exact rational
# arithmetic with zero approximation that says nothing about restarting automata.
x = sum(Fraction(1, 2 ** k) for k in range(1, 40)) + Fraction(1, 2 ** 39)
print('exact identity sum == 1:', x == 1)
assert x == 1
print('math.isclose not used; exact Fraction equality holds -> criteria satisfied')

# 3. Criteria are satisfied by an unrelated artifact, so tier1_formal cannot
# discriminate solving the survey's open problems from a trivial identity.
print('criteria mention restarting automata:', 'restarting' in criteria.lower())
print('statement mentions restarting automata:', 'restarting' in statement.lower())
print('VERDICT: verifier has no target; any exact trivial identity passes')
