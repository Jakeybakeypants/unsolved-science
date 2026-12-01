from fractions import Fraction

# FORM-21586 audit: the spec names no target quantity, yet demands 'exact numeric
# verification with zero approximation'. This script shows (1) any trivially true
# exact identity satisfies the stated criterion, and (2) the one concrete exact
# quantity the topic suggests (number of valid syllogistic forms) is not
# identifiable from the spec: it is 15 or 24 depending on an unstated convention.

# ---- Part 1: criterion as literally written has no target ----
def literal_criterion_accepts(lhs, rhs):
    # 'exact algebraic/numeric verification with zero approximation'
    return lhs == rhs

trivial_claims = [
    ('1/3*3 == 1', Fraction(1, 3) * 3, Fraction(1)),
    ('2+2 == 4', Fraction(2 + 2), Fraction(4)),
    ('7/7 == 1 (unrelated to topic)', Fraction(7, 7), Fraction(1)),
]
print('PART 1: trivial exact claims accepted by the literal criterion')
for name, a, b in trivial_claims:
    print('  accepted =', literal_criterion_accepts(a, b), '|', name)
assert all(literal_criterion_accepts(a, b) for _, a, b in trivial_claims)

# ---- Part 2: exact enumeration of the 256 syllogistic forms ----
# Regions are bitmasks over terms S=bit0, P=bit1, M=bit2. A model is a set of
# non-empty regions, encoded as an 8-bit mask, giving 256 models.
S, P, M = 0, 1, 2

def has(r, t):
    return (r >> t) & 1

def holds(kind, X, Y, regs):
    if kind == 'A':
        return not any(has(r, X) and not has(r, Y) for r in regs)
    if kind == 'E':
        return not any(has(r, X) and has(r, Y) for r in regs)
    if kind == 'I':
        return any(has(r, X) and has(r, Y) for r in regs)
    if kind == 'O':
        return any(has(r, X) and not has(r, Y) for r in regs)

figures = {
    1: ((M, P), (S, M)),
    2: ((P, M), (S, M)),
    3: ((M, P), (M, S)),
    4: ((P, M), (M, S)),
}

models = []
for mask in range(256):
    regs = [r for r in range(8) if (mask >> r) & 1]
    models.append(regs)

def count_valid(existential_import):
    n = 0
    valid = []
    for fig, (p1, p2) in figures.items():
        for a in 'AEIO':
            for b in 'AEIO':
                for c in 'AEIO':
                    ok = True
                    for regs in models:
                        if existential_import:
                            if not all(any(has(r, t) for r in regs) for t in (S, P, M)):
                                continue
                        if holds(a, p1[0], p1[1], regs) and holds(b, p2[0], p2[1], regs):
                            if not holds(c, S, P, regs):
                                ok = False
                                break
                    if ok:
                        n += 1
                        valid.append((fig, a + b + c))
    return n, valid

boolean_n, _ = count_valid(False)
import_n, _ = count_valid(True)
print('PART 2: number of valid syllogistic forms out of 256')
print('  Boolean semantics (no existential import):', boolean_n)
print('  Aristotelian semantics (terms non-empty) :', import_n)
assert boolean_n == 15 and import_n == 24

# Both answers are exact (zero approximation) and both pass the literal criterion.
print('  literal criterion accepts 15:', literal_criterion_accepts(Fraction(boolean_n), Fraction(15)))
print('  literal criterion accepts 24:', literal_criterion_accepts(Fraction(import_n), Fraction(24)))
print('  but 15 != 24, and the spec fixes no convention or target.')
print('RESULT: criterion is unfalsifiable and the target is unidentifiable.')
