from fractions import Fraction as F
import itertools

# Literal reading of FORM-21109 verification: tier1_formal + exact_numeric_verifier,
# criteria = 'exact algebraic/numeric verification with zero approximation'.
# The spec names NO target statement, architecture, dataset, or quantifier,
# so a literal verifier can only check that the submitted exact rational
# identities hold. Any true exact identity is accepted.

def literal_verifier(payload):
    pairs = payload['identities']
    return len(pairs) > 0 and all(F(a) == F(b) for a, b in pairs)

# 0) Fully trivial payload.
trivial = {'identities': [('1', '1'), ('2/4', '1/2')]}
print('trivial 1==1 accepted:', literal_verifier(trivial))

# 1) Claim A: deep LINEAR 2-layer scalar net, L(a,b)=(1-ab)^2/2.
#    Exact: origin is a critical point; Hessian [[0,-1],[-1,0]] has det -1 < 0 (strict saddle).
def gradA(a, b):
    return (-(1 - a*b)*b, -(1 - a*b)*a)
ga = gradA(F(0), F(0))
detH = F(0)*F(0) - F(-1)*F(-1)
linear_payload = {'identities': [(str(ga[0]), '0'), (str(ga[1]), '0'), (str(detH), '-1')]}
print('Claim A (linear net: only saddles, no spurious minima) accepted:', literal_verifier(linear_payload))

# 2) Claim B: 1-unit ReLU net f=relu(w*x+b), one datum x=1,y=1, L=(f-y)^2/2.
#    Dead point (w,b)=(0,-1): loss 1/2 constant on an open box => spurious local min,
#    while (1,0) has loss 0 (global min).
def loss(w, b):
    z = w*1 + b
    f = z if z > 0 else F(0)
    return (f - 1)**2 / 2
L0 = loss(F(0), F(-1))
const_on_box = all(loss(F(0)+dw, F(-1)+db) == L0
                   for dw, db in itertools.product([F(i, 8) for i in range(-1, 2)], repeat=2))
glob = loss(F(1), F(0))
relu_payload = {'identities': [(str(L0), '1/2'), (str(glob), '0'), (str(int(const_on_box)), '1')]}
print('Claim B (ReLU net HAS spurious local min) accepted:', literal_verifier(relu_payload))

# 3) Contradictory-in-spirit claims both pass; neither addresses the source lecture's
#    open problems (landscape of deep nonlinear nets, generic width/depth).
both = literal_verifier(linear_payload) and literal_verifier(relu_payload)
print('Opposite qualitative conclusions both verified as exact:', both)

# 4) A false-looking-but-unrelated check is rejected only if arithmetic fails,
#    i.e. the verifier discriminates arithmetic, not scientific content.
bad = {'identities': [('1', '2')]}
print('arithmetically false payload accepted:', literal_verifier(bad))

# 5) Tier mismatch: criteria allow Lean4/Coq proofs, but the adapter only parses numeric
#    rationals. A Lean proof artifact has no 'identities' and cannot be checked.
lean_like = {'proof_file': 'artifacts/x.lean'}
try:
    literal_verifier(lean_like)
    print('lean payload handled')
except KeyError:
    print('Lean/Coq payload cannot be processed by exact_numeric_verifier (KeyError)')

assert literal_verifier(trivial) and both and not literal_verifier(bad)
print('PROOF: verifier accepts vacuous/unrelated exact claims; no target statement is defined.')
