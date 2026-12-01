from fractions import Fraction


def observables(n, count):
    # Units: rest mass and speed of light are both one.
    # Equal populations with opposite momenta give zero net momentum.
    # Set volume equal to count to keep number density fixed.
    assert n > 1 and count > 0 and count % 2 == 0
    momentum = Fraction(n * n - 1, 2 * n)
    energy = Fraction(n * n + 1, 2 * n)
    assert energy > 0 and energy * energy == 1 + momentum * momentum
    per_particle = energy - momentum
    total = count * per_particle
    bounded_total = total / (1 + total)
    assert per_particle == Fraction(1, n)
    assert bounded_total == Fraction(count, n + count)
    return per_particle, bounded_total


print('Exact diagnostic: energy excess over massless dispersion')
print('k | per-particle excess | bounded total for N=k, k^2, k^3 at n=k^2')
for k in (2, 10, 100, 1000):
    n = k * k
    rows = [observables(n, count) for count in (k, n, k * n)]
    assert all(delta == Fraction(1, n) for delta, _ in rows)
    totals = [value for _, value in rows]
    assert totals == [Fraction(1, k + 1), Fraction(1, 2), Fraction(k, k + 1)]
    print(f'{k} | {rows[0][0]} | ' + ', '.join(map(str, totals)))
print('For all even k, the exact path formulas tend to 0, 1/2, and 1.')
print('At fixed N the bounded total tends to 0 as n grows.')
print('At fixed n the bounded total tends to 1 as N grows.')
print('The per-particle excess tends to 0 uniformly in N.')
