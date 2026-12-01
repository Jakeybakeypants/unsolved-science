from fractions import Fraction as F
from math import prod


def audit(nodes, hidden):
    # Quaternion IVP: q' = i*q + j - t*k, q(0) = 0.
    # q(t) = (t + h(t))*j, where h is a scaled product of squared factors.
    # Since i*j = k, the residual in (j, k) coordinates is (h', -h).
    assert F(0) in nodes and hidden not in nodes
    scale = F(1) / prod((hidden - s)**2 for s in nodes)

    def candidate(t):
        factors = [(t - s)**2 for s in nodes]
        h = scale * prod(factors)
        dh = scale * sum(2 * (t - s) * prod(factors[:r] + factors[r+1:])
                         for r, s in enumerate(nodes))
        return t + h, (dh, -h)

    initial_value, _ = candidate(F(0))
    assert initial_value == 0
    checked = sum(candidate(t)[1] == (0, 0) for t in nodes)
    assert checked == len(nodes)
    value, residual = candidate(hidden)
    error = abs(value - hidden)
    assert error == 1 and residual[1] == -1
    print(f'Exact residual checks passed: {checked}/{len(nodes)}; initial value exact: {initial_value == 0}')
    print(f'Unchecked t={hidden}: state error norm={error}; residual (j,k)=({residual[0]},{residual[1]}); residual norm squared={sum(x*x for x in residual)}')


audit([F(0), F(1, 2), F(1)], F(1, 4))
