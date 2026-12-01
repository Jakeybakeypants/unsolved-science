from fractions import Fraction as F
import random, math

# Model of the spec's stated check: 'exact algebraic/numeric verification with zero approximation'.
# PHYS-21175 gives no target quantity, so the only checkable content is exact
# arithmetic consistency, e.g. mass fractions that are >= 0 and sum to exactly 1.
def exact_verifier(payload):
    fr = [F(v) for v in payload['mass_fractions'].values()]
    return all(x >= 0 for x in fr) and sum(fr) == 1

print('=== Exploit 1: closure forced by a residual bin ===')
rng = random.Random(1)
species = ['sulfate', 'nitrate', 'ammonium', 'OC', 'EC', 'dust']
for identified_share in (0.95, 0.50, 0.01):
    total = 10.0  # ug/m3 gravimetric PM mass
    raw = [rng.random() for _ in species]
    s = sum(raw)
    masses = [identified_share * total * r / s for r in raw]
    resid = F(total) - sum(F(m) for m in masses)  # exact rational residual
    payload = {'mass_fractions': {sp: F(m) / F(total) for sp, m in zip(species, masses)}}
    payload['mass_fractions']['unidentified'] = resid / F(total)
    ok = exact_verifier(payload)
    print(f'identified share {identified_share:5.2f} -> unidentified '
          f'{float(resid / F(total)):.3f}, exact verifier passes: {ok}')
    assert ok

print('\n=== Exploit 2: vacuous payload passes ===')
vac = {'mass_fractions': {'anything': 1}}
print('single-bin payload passes:', exact_verifier(vac))
assert exact_verifier(vac)

print('\n=== Exploit 3: bulk composition conflates distinct observables (mixing state) ===')
def chi(particles):
    # Riemer-Wexler style mixing-state index; particles have equal mass
    n = len(particles)
    def D(p):
        return math.exp(-sum(x * math.log(x) for x in p if x > 0))
    Da = sum(D(p) for p in particles) / n
    bulk = [sum(p[i] for p in particles) / n for i in range(len(particles[0]))]
    Dg = D(bulk)
    return bulk, (Da - 1) / (Dg - 1)
internal = [[0.5, 0.5]] * 100                  # every particle is 50/50 sulfate/OC
external = [[1.0, 0.0]] * 50 + [[0.0, 1.0]] * 50  # half pure sulfate, half pure OC
bA, cA = chi(internal)
bB, cB = chi(external)
print('bulk fractions A:', bA, ' B:', bB)
print('mixing state chi A: %.3f  B: %.3f' % (cA, cB))
assert bA == bB and abs(cA - cB) > 0.99
print('Exact bulk check cannot tell them apart; CCN/optical/health behaviour differs.')

print('\n=== Exploit 4: genuine measurements can never meet zero-approximation equality ===')
rng = random.Random(7)
equal = 0
N = 1000
for _ in range(N):
    a = 0.30 + rng.gauss(0, 0.01)
    b = 0.30 + rng.gauss(0, 0.01)
    equal += (F(a) == F(b))
print(f'exactly equal replicate pairs: {equal}/{N}')
assert equal == 0
print('Empirical aerosol composition (an observational question) cannot be certified by a')
print('tier1_formal exact verifier: either it is vacuous (1-3) or rejects all real data (4).')
