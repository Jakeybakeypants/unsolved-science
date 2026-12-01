def make_polynomial(count):
    # Sparse integer coefficients of P = product of (y - x**j).
    p = {(0, 0): 1}
    for j in range(1, count + 1):
        q = {}
        for (a, b), c in p.items():
            q[a, b + 1] = q.get((a, b + 1), 0) + c
            q[a + j, b] = q.get((a + j, b), 0) - c
        p = {key: c for key, c in q.items() if c}
    return p


def restrict(p, power):
    # Substitute y = x**power; None denotes y = 0.
    result = {}
    for (a, b), c in p.items():
        if power is None and b:
            continue
        k = a if power is None else a + power * b
        result[k] = result.get(k, 0) + c
    return {k: c for k, c in result.items() if c}


for count in (1, 4, 16, 32):
    p = make_polynomial(count)
    matches = sum(not restrict(p, j) for j in range(1, count + 1))
    assert matches == count
    missed = restrict(p, None)
    degree = count * (count + 1) // 2
    assert missed == {degree: (-1)**count}
    # In t = 1/x, the coefficient of dt in -dP is a Laurent polynomial.
    form = {-k - 1: k * c for k, c in missed.items() if k}
    pole = -min(form)
    assert pole == degree + 1 and pole > 1
    print(f'{matches}/{count} exact polynomial identities on checked curves; '
          f'on y=0 at infinity, d-dP has pole order {pole} with leading '
          f'coefficient {form[-pole]}, while d has no pole')

print('For any nonzero Laurent gauge g=t**m*u with u a power-series unit, '
      'dg/g=m*dt/t+du/u has pole order at most 1. '
      'Thus the missed pole cannot be removed by a rank-one gauge.')
