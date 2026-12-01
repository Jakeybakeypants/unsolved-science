from fractions import Fraction as F

STATEMENT = 'Peer-reviewed open frontier (2019, 44 citations) in Computer Science > Computer Vision. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
CRITERIA = 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.'

# 1. The statement names no GAN question, object, quantity or threshold.
terms = ['gan', 'adversarial', 'generator', 'discriminator', 'mode collapse', 'converge', 'equilibrium', 'divergence', 'evaluation']
hits = [t for t in terms if t in STATEMENT.lower()]
print('GAN-specific terms in statement:', len(hits), hits)
assert len(hits) == 0

# 2. Literal reading of the criteria: any exact rational identity passes.
def literal_verifier(payload):
    return F(payload['lhs']) == F(payload['rhs'])

trivial = [
    {'lhs': F(1, 3) + F(1, 6), 'rhs': F(1, 2)},
    {'lhs': F(7) * F(8), 'rhs': F(56)},
]
for p in trivial:
    print('GAN-unrelated payload accepted by exact criteria:', p, literal_verifier(p))
    assert literal_verifier(p)

# 3. Two equally exact formalizations of 'do GAN dynamics converge?' on the
# bilinear game min_x max_y x*y give opposite verdicts, so the exact check
# cannot identify which question is being asked.
eta = F(1, 10)
steps = 200

def simultaneous(x, y):
    return x - eta * y, y + eta * x

def alternating(x, y):
    x2 = x - eta * y
    return x2, y + eta * x2

x, y = F(1), F(0)
n0 = x * x + y * y
for _ in range(steps):
    nx, ny = simultaneous(x, y)
    # exact identity: |z|^2 grows by exactly (1 + eta^2) each step
    assert nx * nx + ny * ny == (x * x + y * y) * (1 + eta * eta)
    x, y = nx, ny
sim_ratio = (x * x + y * y) / n0
assert sim_ratio == (1 + eta * eta) ** steps
print('simultaneous GD exact |z|^2 ratio after', steps, 'steps =', float(sim_ratio), '(diverges)')

x, y = F(1), F(0)
max_norm = x * x + y * y
for _ in range(steps):
    x, y = alternating(x, y)
    max_norm = max(max_norm, x * x + y * y)
print('alternating GD exact max |z|^2 over', steps, 'steps =', float(max_norm), '(bounded, orbit stays on an ellipse)')
assert max_norm < 3
assert float(sim_ratio) > 7

print('RESULT: exact_numeric_verifier accepts unrelated identities and both opposite GAN-convergence formalizations; no problem-specific target is defined.')
