from itertools import product

# FORM-21271 audit: the spec names no concrete target, so an 'exact, zero-approximation'
# verifier has nothing to check except generic axioms. Trivial objects then pass.
# Also: finite exact checks are not proofs, so the tier1_formal vs exact_numeric_verifier
# pairing is mismatched.

def is_bci(elems, op, zero=0):
    """Exhaustive exact check of the BCI-algebra axioms on a finite carrier."""
    for x, y, z in product(elems, repeat=3):
        if op(op(op(x, y), op(x, z)), op(z, y)) != zero:
            return False
    for x, y in product(elems, repeat=2):
        if op(op(x, op(x, y)), y) != zero:
            return False
    for x in elems:
        if op(x, x) != zero:
            return False
    for x, y in product(elems, repeat=2):
        if op(x, y) == zero and op(y, x) == zero and x != y:
            return False
    return True

# 1) Trivial passes: Z_n with x*y = x-y mod n is a BCI algebra for every n.
# The criteria give no size, novelty, or problem link, so each is an 'exact verification'.
passed = []
for n in range(1, 31):
    els = list(range(n))
    if is_bci(els, lambda a, b, n=n: (a - b) % n):
        passed.append(n)
print('Z_n (x*y=x-y mod n) accepted for n =', passed[0], '..', passed[-1],
      '- count', len(passed), 'of 30; none answers any open problem')

# 2) One-element algebra also passes.
print('one-element algebra accepted:', is_bci([0], lambda a, b: 0))

# 3) Finite exact check is not a proof. This op equals x-y on Z except at (5000,0).
def bad(x, y):
    if x == 5000 and y == 0:
        return 7
    return x - y

window = list(range(-40, 41))
print('bad op passes exhaustive window check [-40,40]:', is_bci(window, bad))
x, y = 5000, 0
v = bad(bad(x, bad(x, y)), y)
print('axiom (x*(x*y))*y = 0 at (5000,0) evaluates to', v, '-> FAILS globally')

# 4) Title ambiguity: 'BCI' could be BCI algebras, the BCI combinator basis, or
# brain-computer interfaces. The catalog statement is a generic template and does not
# disambiguate, so the criteria cannot select a target.
readings = ['BCI-algebra (logical algebra)', 'BCI combinatory logic (B,C,I)', 'brain-computer interface']
print('plausible readings of title token BCI:', len(readings), readings)
assert len(passed) == 30
print('PROOF: spec admits arbitrary trivial artifacts and has no problem-specific target')
