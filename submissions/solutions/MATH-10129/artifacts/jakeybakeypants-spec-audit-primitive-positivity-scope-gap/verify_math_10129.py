def intersection(u, v):
    return u[0] * v[1] + u[1] * v[0]


def signed_square(d):
    return -intersection(d, d)


def audit_polarization(h):
    # On P^1 x P^1, the two ruling classes generate divisor classes.
    # For H=(a,b), H.D=bx+ay, so its rational kernel is spanned by (a,-b).
    a, b = h
    assert a > 0 and b > 0
    p = (a, -b)
    assert intersection(h, p) == 0
    assert signed_square(p) == 2 * a * b > 0
    assert signed_square(h) == -2 * a * b < 0
    print(f'H={h}: primitive generator P={p}, H.P={intersection(h, p)}')
    print(f'  On the entire primitive line: -(tP)^2 = {signed_square(p)}*t^2, positive for rational t != 0')
    print(f'  On the full divisor space: -H^2 = {signed_square(h)}, so positivity fails')
    return p


if __name__ == '__main__':
    h1, h2 = (1, 1), (1, 2)
    p1 = audit_polarization(h1)
    audit_polarization(h2)
    assert intersection(h2, p1) == 1
    print(f'Changing H from {h1} to {h2} changes H.P for P={p1} from 0 to {intersection(h2, p1)}')
    print('Exact result: primitive positivity passes for each tested polarization; full-space positivity fails for both. Neither test establishes the universal conjecture.')
