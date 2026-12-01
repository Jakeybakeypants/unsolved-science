from fractions import Fraction
from math import gcd, isqrt


def modulus_limit(x):
    return isqrt(isqrt(x ** 3))


cutoff = 256
limit = modulus_limit(cutoff)
residues = {q: [a for a in range(q) if gcd(a, q) == 1]
            for q in range(1, limit + 1)}
counts = {q: [0] * q for q in residues}
prime_count = 0
checks = 0
fitted = Fraction(0)
for x in range(2, cutoff + 1):
    if all(x % d for d in range(2, isqrt(x) + 1)):
        prime_count += 1
        for q, row in counts.items():
            row[x % q] += 1
    discrepancy = Fraction(0)
    for q in range(1, modulus_limit(x) + 1):
        phi = len(residues[q])
        numerator = max(abs(phi * counts[q][a] - prime_count)
                        for a in residues[q])
        discrepancy += Fraction(numerator, phi)
        checks += 1
    fitted = max(fitted, discrepancy * Fraction(x.bit_length() ** 2, x))

print(f'Exact finite fit: x=2 through {cutoff}, {checks} modulus checks')
print(f'Smallest constant for theta=3/4 and A=2 on this window: {fitted}')

# Both continuations equal the true prime indicator through the cutoff.
# One adds no events; the other adds every integer congruent to 1 mod 3.
for k in (24, 48, 96):
    x = 2 ** k
    new = (x - 1) // 3 - (cutoff - 1) // 3
    scale = Fraction(x.bit_length() ** 2, x)
    assert 3 <= modulus_limit(x) and x >= 8 * cutoff + 6
    bad_q3 = Fraction(abs(2 * counts[3][1] + new - prime_count), 2)
    assert bad_q3 >= Fraction(x, 12)
    bad_lower = bad_q3 * scale
    good_upper = prime_count * modulus_limit(x) * scale
    print(f'x=2^{k}: stopped score <= {good_upper}; biased score >= {bad_lower}')

assert good_upper < fitted < bad_lower
print('The two continuations agree on every finite check. The stopped bound tends to zero; the biased q=3 score is at least (k+1)^2/12.')
