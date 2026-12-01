from fractions import Fraction

spec = {
    'title': 'The bounded $$L^2$$ L 2 curvature conjecture',
    'status': 'open',
    'publication_year': 2015,
    'doi': '10.1007/s00222-014-0567-3',
    'statement': 'Peer-reviewed open frontier (2015, 220 citations) in Mathematics > Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Statement carries no mathematical content
math_markers = ['Einstein', 'vacuum', 'curvature', 'H^s', 'L^2', 'existence', 'time of existence', 'initial data', 'Ricci', 'norm', 'bound', 'theorem']
stmt = spec['statement']
found = [m for m in math_markers if m.lower() in stmt.lower()]
print('math markers in statement:', len(found), found)

# 2. Title is a garbled duplicate render of the same LaTeX token
t = spec['title']
print('title has both raw LaTeX and rendered form:', ('$$L^2$$' in t) and ('L 2' in t))

# 3. The cited source is the 2015 Inventiones paper that proves the conjecture
# (Klainerman-Rodnianski-Szeftel); status stays 'open' although the title is a resolved theorem.
print('source year:', spec['publication_year'], '| status flag:', spec['status'])

# 4. Verifier mismatch: the criteria are a disjunction, and the 'exact numeric' branch
# accepts any irrelevant exact computation because no target quantity, input schema,
# or expected value is specified.
def exact_numeric_verifier(payload):
    a = Fraction(payload['lhs'])
    b = Fraction(payload['rhs'])
    return a == b  # zero approximation

junk = {'lhs': '1/3', 'rhs': '2/6'}  # unrelated to Einstein vacuum equations
print('irrelevant payload accepted by exact verifier:', exact_numeric_verifier(junk))

# 5. A PDE regularity theorem (data in H^2 gives a time of existence bounded below
# in terms of the norm only) is a universally quantified statement over an infinite-dimensional
# data space; no finite exact numeric witness can verify it.
print('tier/adapter mismatch: tier1_formal claims', spec['adapter'], 'for a PDE theorem; verifier_repo is pending')

assert len(found) == 0
assert exact_numeric_verifier(junk)
print('PROOF: spec admits a vacuous passing payload and describes an already-proved theorem as open')
