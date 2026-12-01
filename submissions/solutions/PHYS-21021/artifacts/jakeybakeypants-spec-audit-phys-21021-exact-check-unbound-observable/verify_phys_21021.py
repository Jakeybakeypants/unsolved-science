from fractions import Fraction as Q


def mixture(terms):
    assert all(w >= 0 for w, _ in terms)
    assert sum(w for w, _ in terms) == 1
    assert all(sum(x * x for x in v) == 1 for _, v in terms)
    return tuple(tuple(sum(w * v[i] * v[j] for w, v in terms)
                       for j in range(4)) for i in range(4))


def marginal(rho, keep):
    def index(a, b):
        return 2 * a + b if keep == 0 else 2 * b + a
    return tuple(tuple(sum(rho[index(i, k)][index(j, k)] for k in range(2))
                       for j in range(2)) for i in range(2))


def bell_fidelity(rho):
    return sum(rho[i][j] for i in (0, 3) for j in (0, 3)) / 2


half = Q(1, 2)
# Twice the Bell amplitudes squared gives the rational projector entries.
bell = tuple(tuple(half if i in (0, 3) and j in (0, 3) else Q(0)
                   for j in range(4)) for i in range(4))
assert sum(bell[i][i] for i in range(4)) == 1
assert all(sum(bell[i][k] * bell[k][j] for k in range(4)) == bell[i][j]
           for i in range(4) for j in range(4))
# The symmetric idempotent Bell matrix is positive and rank one.
dephased = mixture(((half, (1, 0, 0, 0)), (half, (0, 0, 0, 1))))
expected_probs = (half, 0, 0, half)
expected_marginal = ((half, 0), (0, half))


def population_check(rho):
    return (tuple(rho[i][i] for i in range(4)) == expected_probs
            and all(marginal(rho, k) == expected_marginal for k in range(2)))


assert population_check(bell) and population_check(dephased)
assert bell_fidelity(bell) == 1
assert bell_fidelity(dephased) == half
for name, rho in (('Bell', bell), ('dephased', dephased)):
    print(f'{name}: exact population and marginal check={population_check(rho)}; '
          f'Bell fidelity={bell_fidelity(rho)}; '
          f'exact unit-fidelity check={bell_fidelity(rho) == 1}')
print(f'Fidelity gap despite identical checked statistics: {bell_fidelity(bell) - bell_fidelity(dephased)}')
print('These are two example acceptance predicates, not a run of the pending adapter.')
