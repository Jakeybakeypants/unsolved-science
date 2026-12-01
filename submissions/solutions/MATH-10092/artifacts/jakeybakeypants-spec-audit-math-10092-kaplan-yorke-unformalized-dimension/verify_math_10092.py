import math

# Audit of MATH-10092: the statement is only a title. It does not say which
# dimension D_KY should equal, for which systems, or for which invariant measure.
# The verifier is 'exact_numeric_verifier ... zero approximation'.
# Demo: one system with fixed Lyapunov exponents gives several different,
# individually defensible 'dimensions', and exact equality with a log-valued
# KY number cannot be checked in floating point.

def ky_dimension(exps):
    # Kaplan-Yorke: j + (sum of first j exps)/|lambda_{j+1}|, exps sorted descending
    s = 0.0
    for j, l in enumerate(exps):
        if s + l < 0:
            return j + s / abs(l)
        s += l
    return float(len(exps))

# Bedford-McMullen carpet: m=2 row divisions, n=3 column divisions, N=4 maps,
# row occupancy t=(3,1). Every ergodic measure has the same Lyapunov exponents.
m, n = 2, 3
t = [3, 1]
N = sum(t)
s = len(t)

# Lyapunov exponents of the uniform Bernoulli measure (mapping rates log m, log n)
lam = [-math.log(m), -math.log(n)]

# Entropy of uniform Bernoulli measure
h = math.log(N)
# KY-type dimension via entropy: 1 + (h - log m)/log n when h >= log m
d_ky = 1 + (h - math.log(m)) / math.log(n)

# Hausdorff dimension of the carpet (McMullen)
d_H = math.log(sum(tj ** (math.log(m) / math.log(n)) for tj in t)) / math.log(m)
# Box dimension
d_B = math.log(s) / math.log(m) + math.log(N / s) / math.log(n)
# Ledrappier-Young dimension of the uniform Bernoulli measure
p = [tj / N for tj in t]
h_pi = -sum(x * math.log(x) for x in p)
d_mu = h_pi / math.log(m) + (h - h_pi) / math.log(n)

print('Lyapunov exponents (same for all Bernoulli measures):', lam)
print('KY-type dimension     :', round(d_ky, 6))
print('Hausdorff dim of set  :', round(d_H, 6))
print('Box dim of set        :', round(d_B, 6))
print('LY dim of Bernoulli mu:', round(d_mu, 6))
vals = [d_ky, d_H, d_B, d_mu]
print('spread across candidate dimensions:', round(max(vals) - min(vals), 6))
assert max(vals) - min(vals) > 0.05, 'candidates should disagree'

# The 'exact / zero approximation' criterion cannot be evaluated in floats:
# KY dimensions are logarithm ratios, generally irrational.
x = math.log(3) / math.log(2)
print('log2(3) as float:', repr(x))
print('float identity (log3/log2)*log2 == log3:', x * math.log(2) == math.log(3))

# A tolerance-based 'exact' check passes trivially on a hand-picked linear
# system (area-preserving-in-part baker map, exps +ln2, -ln4):
ky_baker = ky_dimension([math.log(2), -math.log(4)])
print('KY of toy linear map:', ky_baker, '-> trivially equals 1.5 =', abs(ky_baker - 1.5) < 1e-12)
print('A single such example satisfies the numeric check but proves nothing about the universal conjecture.')
