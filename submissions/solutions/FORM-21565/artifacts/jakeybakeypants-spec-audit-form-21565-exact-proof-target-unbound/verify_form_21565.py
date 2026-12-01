def transfer_coefficients(d):
    # A = diag(0, d), B = (1, 1), C = (1, 0), and D = 0.
    # Coefficients are in ascending powers of z.
    # Compute C adj(zI - A) B and det(zI - A) exactly.
    b = (1, 1)
    c = (1, 0)
    numerator = (-d * c[0] * b[0], c[0] * b[0] + c[1] * b[1])
    denominator = (0, -d, 1)
    return numerator, denominator


def impulse_state(d, steps):
    x0, x1 = 0, 0
    outputs = []
    for t in range(steps):
        outputs.append(x0)
        u = int(t == 0)
        x0, x1 = u, d * x1 + u
    outputs.append(x0)
    return x1, outputs


for d in (0, 2):
    numerator, denominator = transfer_coefficients(d)
    assert numerator[-1] == 1
    assert denominator == (0,) + numerator
    # The polynomial identity proves H(z) = 1/z, not just agreement on samples.
    # Thus with zero initial state, y[t+1] = u[t] and the induced gain is 1.
    internal = abs(d) < 1
    x1, y = impulse_state(d, 64)
    assert y == [0, 1] + [0] * 63
    assert x1 == (0 if d == 0 else 2**63)
    print(f'd={d}: exact H(z)=1/z; zero-state induced l_inf gain=1; internally Schur stable={internal}; x_2[64]={x1}')

assert impulse_state(0, 64)[1] == impulse_state(2, 64)[1]
print('Same exact input-output stability certificate, opposite internal stability verdicts.')
print('For d=2, the bounded impulse gives x_2[t]=2**(t-1) for every t>=1, so the hidden state is unbounded.')
