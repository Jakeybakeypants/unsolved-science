from math import gcd, isqrt

C_MAX = 400
E_MAX = 14

def primitive_triples(cmax):
    out = []
    for a in range(1, cmax):
        for b in range(a + 1, cmax):
            c2 = a * a + b * b
            c = isqrt(c2)
            if c > cmax:
                break
            if c * c == c2 and gcd(gcd(a, b), c) == 1:
                out.append((a, b, c))
    return out

def extra_solutions(a, b, c, emax):
    cp = {}
    for z in range(1, 3 * emax):
        cp[c ** z] = z
    found = []
    for x in range(1, emax + 1):
        for y in range(1, emax + 1):
            v = a ** x + b ** y
            if v in cp:
                found.append((x, y, cp[v]))
    return found

trip = primitive_triples(C_MAX)
bad = []
for (a, b, c) in trip:
    sols = extra_solutions(a, b, c, E_MAX)
    if sols != [(2, 2, 2)]:
        bad.append(((a, b, c), sols))

print('primitive triples tested (c <= %d): %d' % (C_MAX, len(trip)))
print('exponent box: 1..%d' % E_MAX)
print('triples with a solution other than (2,2,2) in box: %d' % len(bad))
print('exact, zero-approximation integer check PASSES on finite box:', len(bad) == 0)

# Quantify the gap between what the verifier can certify and the claim.
print('Conjecture quantifies over infinitely many triples and unbounded exponents.')
print('Fraction of exponent space covered is 0 (finite box in an infinite domain).')
print('A bounded exact check satisfies the criteria text but proves nothing:')
print('  criteria say "exact numeric verification with zero approximation"')
print('  and name no target statement, bound, or primitive-triple restriction.')

# Dropping the primitivity hypothesis (not stated in the criteria) changes the object.
nonprim = 0
for (a, b, c) in primitive_triples(60):
    for k in range(2, 6):
        s = extra_solutions(a * k, b * k, c * k, 8)
        if s != [(2, 2, 2)]:
            nonprim += 1
print('scaled (non-primitive) triples with extra/missing solutions in small box:', nonprim)
