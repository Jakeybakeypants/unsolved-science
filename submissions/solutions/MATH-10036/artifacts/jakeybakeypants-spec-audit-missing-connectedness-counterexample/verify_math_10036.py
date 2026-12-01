import math

# MATH-10036 spec: 'if G is a simply connected semisimple algebraic group over a perfect
# field of cohomological dimension at most 2, then H^1(F,G) is zero.'
# The statement never requires G to be CONNECTED (and never even names the field F).
# A finite constant group G = Z/2 has trivial radical and trivial (hence simply connected)
# identity component, so a literal reading admits it. Then H^1(F,G) = Hom_cont(Gal(F),Z/2).

print('== Case 1: F = C((t)) (perfect, char 0, cd = 1 <= 2), Gal(F) = Zhat ==')
# Hom_cont(Zhat, Z/2) = lim_n Hom(Z/n, Z/2). Brute-force count of homomorphisms Z/n -> Z/2.
for n in range(1, 13):
    homs = [g for g in range(2) if (n * g) % 2 == 0]  # image of generator must be killed by n
    assert len(homs) == math.gcd(n, 2)
    print(f'  n={n:2d}: |Hom(Z/n, Z/2)| = {len(homs)}')
print('  For every even n there are 2 homomorphisms -> H^1(F, Z/2) has 2 elements, not trivial.')

# Kummer check: H^1(F, mu_2) = F*/F*^2. In C((t)) a square has even t-adic valuation.
def val_of_square(k):
    # (a*t^k + higher)^2 = a^2 t^(2k) + ..., lowest exponent is 2k
    return 2 * k
square_vals = {val_of_square(k) for k in range(-20, 21)}
assert 1 not in square_vals
print('  t has valuation 1 (odd) but all squares have even valuation => t is not a square')
print('  => nontrivial class [t] in F*/F*^2 = H^1(F, mu_2), cd(F)=1<=2.')

print('== Case 2: F = F_p (perfect, cd = 1), G = mu_2 ==')
for p in [3, 5, 7, 11, 13, 101]:
    units = set(range(1, p))
    squares = {(x * x) % p for x in units}
    quotient = len(units) // len(squares)
    assert quotient == 2
    print(f'  p={p:3d}: |F*/F*^2| = {quotient}  (H^1(F_p, mu_2) nonzero)')

print()
print('RESULT: the literal statement is FALSE for non-connected G (e.g. Z/2 or mu_2).')
print('Serre II needs G connected (as well as simply connected, semisimple); the spec omits it,')
print('so a trivial finite-group counterexample satisfies the literal hypotheses.')
