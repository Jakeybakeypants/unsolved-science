import math


def lucas_lehmer(p):
    if p == 2:
        return True
    M = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % M
    return s == 0


def smallest_factor(n):
    if n % 2 == 0:
        return 2
    f = 3
    while f * f <= n:
        if n % f == 0:
            return f
        f += 2
    return n


print('=== MATH-10406 spec audit ===')

# 1. The sequence is never defined in the spec. Standard one: c0=2, c_{n+1}=2^{c_n}-1.
std = [2, 3, 7, 127, (1 << 127) - 1]
ok = [lucas_lehmer(1)] if False else []
primes_ok = (
    lucas_lehmer(2) and lucas_lehmer(3) and lucas_lehmer(7) and lucas_lehmer(127)
)
print('Standard c0..c4 = 2, 3, 7, 127, 2^127-1; Lucas-Lehmer confirms c1..c4 prime:', primes_ok)
assert primes_ok
assert std[4] == (1 << std[3]) - 1

# 2. The 'thus all composite after some point' clause is a trivial theorem:
# if m = a*b (1<a<=b) then (2^a-1) | (2^m-1) and 1 < 2^a-1 < 2^m-1.
bad = 0
checked = 0
for m in range(4, 3000):
    d = smallest_factor(m)
    if d == m:
        continue
    checked += 1
    if ((1 << m) - 1) % ((1 << d) - 1) != 0 or not (1 < (1 << d) - 1 < (1 << m) - 1):
        bad += 1
print('Propagation lemma checked for', checked, 'composite exponents; counterexamples:', bad)
assert bad == 0

# 3. Spec does not fix the seed/indexing. Seed c0=4 literally gives 'a composite
# Catalan-Mersenne number' instantly, and the propagation clause then holds.
c = [4]
c.append((1 << c[0]) - 1)   # 15
c.append((1 << c[1]) - 1)   # 32767
print('Seed-4 variant: c1 =', c[1], '=', 3, '*', 5, '; c2 =', c[2], 'smallest factor', smallest_factor(c[2]))
assert c[1] == 15 and smallest_factor(c[1]) == 3
assert c[2] == 32767 and smallest_factor(c[2]) == 7
# c3 = 2^32767-1 divisible by 2^7-1 = 127:
print('Seed-4 variant: 127 | c3 :', pow(2, c[2], 127) == 1)
assert pow(2, c[2], 127) == 1
print('=> literal statement satisfied by an unspecified-seed sequence; no canonical definition enforced.')

# 4. Certificate format missing: a factor q of c5 = 2^(2^127-1)-1 is verifiable in
# microseconds via pow(2, c4, q) == 1 even though c5 has ~5e37 digits.
# Any prime factor q has the form 2*k*c4+1 with q = +-1 mod 8.
p = std[4]
found = None
count = 0
for k in range(1, 100001):
    q = 2 * k * p + 1
    if q % 8 not in (1, 7):
        continue
    count += 1
    if pow(2, p, q) == 1:
        found = q
        break
print('Tested', count, 'candidate divisors of c5 (k<=100000); factor found:', found)
# Verification cost of an arbitrary claimed witness is trivial, but the spec gives no
# format, bound on q, or index convention for such a witness:
q_fake = 1
print('Degenerate witness q=1 passes naive check pow(2,p,q)==1 ?', pow(2, p, q_fake) == 1, '(Python gives 0; naive checkers using q|2^p-1 would accept q=1 unless 1<q<c5 is required)')
print('Naive divisibility form (pow(2,p,1) - 1) % 1 == 0 :', (pow(2, p, q_fake) - 1) % q_fake == 0)
assert (pow(2, p, q_fake) - 1) % q_fake == 0

print('\nSubfield label in catalog: Probability Theory (should be Number Theory).')
print('RESULT: statement is under-specified (no sequence, existential only, redundant consequent, no certificate format).')
