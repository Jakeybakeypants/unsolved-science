from fractions import Fraction


def stationary(p, q, n):
    r = p / q
    w = [r ** i for i in range(n + 1)]
    z = sum(w)
    return [x / z for x in w]


def certify(pi, p, q):
    # Exact, zero-approximation certificate: normalisation, positivity, detailed balance.
    ok_sum = sum(pi) == 1
    ok_pos = all(x > 0 for x in pi)
    ok_bal = all(pi[i] * p == pi[i + 1] * q for i in range(len(pi) - 1))
    return ok_sum and ok_pos and ok_bal


def mean(pi):
    return float(sum(i * x for i, x in enumerate(pi)))


cases = [
    ("stable   (lambda<mu)", Fraction(1, 3), Fraction(2, 3)),
    ("critical (lambda=mu)", Fraction(1, 2), Fraction(1, 2)),
    ("unstable (lambda>mu)", Fraction(2, 3), Fraction(1, 3)),
]
sizes = [25, 50, 100, 200]
results = {}
for name, p, q in cases:
    row = []
    for n in sizes:
        pi = stationary(p, q, n)
        cert = certify(pi, p, q)
        row.append((n, cert, mean(pi)))
    results[name] = row
    print(name)
    for n, cert, m in row:
        print("   N=%4d  exact_certificate_valid=%s  mean_queue=%.6f" % (n, cert, m))

# 1. The exact verifier accepts every case, including the transient and null-recurrent ones.
for name, row in results.items():
    assert all(c for _, c, _ in row), name

# 2. Only the N-dependence of the output tells the cases apart, and a single-N check cannot see it.
st = results[cases[0][0]]
un = results[cases[2][0]]
assert abs(st[-1][2] - st[-2][2]) < 1e-9
assert un[-1][2] - un[-2][2] > 90

print()
print("RESULT: exact zero-approximation certificates are valid (True) for stable,")
print("critical AND unstable systems at every truncation level N.")
print("A tier1 'exact numeric' verifier with no defined stability predicate, limit or")
print("instance format accepts a truncated-chain 'proof of stability' for a transient system.")
print("Unstable mean queue grows ~N-1 (N=100: %.3f, N=200: %.3f); stable stays at 1." % (un[-2][2], un[-1][2]))
