import math

spec = {
    'id': 'SOC-20550',
    'title': 'A Successful Senior Seminar: Unsolved Problems in Number Theory',
    'domain': 'Social Sciences',
    'subfield': 'STEM Education',
    'statement': 'Peer-reviewed open frontier (2014, 0 citations) in Education > STEM Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

def tokens(s):
    out = []
    for t in s.replace('/', ' ').replace(',', ' ').replace('.', ' ').split():
        out.append(t.lower())
    return out

crit = tokens(spec['criteria'])
stmt = tokens(spec['statement'])

# 1. Quantitative content of the acceptance criteria
numeric = [t for t in crit if t.replace('-', '').isdigit()]
print('criteria tokens:', len(crit), '| numeric thresholds:', len(numeric))
print('statement names a concrete problem (conjecture/theorem/function):',
      any(k in stmt for k in ('conjecture', 'theorem', 'prove', 'bound', 'function')))

# 2. Tier/verifier mismatch: lab confirmation for a pure-math education paper
lab_terms = ('experimental', 'lab')
print('tier3 requires lab-type stage:', any(t in crit for t in lab_terms),
      '| yet subject is number-theory pedagogy (no assay, organism, instrument)')
print('criteria has an "or expert review" escape hatch that makes stage 2 unfalsifiable:', 'or' in crit and 'review' in crit)

# 3. Faithful mock of the only acceptance logic the criteria define
def verify(payload):
    stage1 = bool(payload.get('analytical_screen'))
    stage2 = bool(payload.get('lab_or_expert_review'))
    return stage1 and stage2

# Payload A: genuine-looking, Goldbach checked for even n <= 10000
def is_prime(n):
    if n < 2:
        return False
    for d in range(2, math.isqrt(n) + 1):
        if n % d == 0:
            return False
    return True

gold_ok = all(any(is_prime(p) and is_prime(n - p) for p in range(2, n // 2 + 1))
              for n in range(4, 2001, 2))
A = {'analytical_screen': 'Goldbach holds for even n<=2000: %s' % gold_ok,
     'lab_or_expert_review': 'reviewer: looks fine'}

# Payload B: blatantly false claim 'every odd n>1 is prime', screened only up to 7
B = {'analytical_screen': 'all odd n in 3..7 are prime: %s' % all(is_prime(n) for n in range(3, 8, 2)),
     'lab_or_expert_review': 'reviewer: looks fine'}
counter = next(n for n in range(3, 100, 2) if not is_prime(n))

# Payload C: empty-substance self-attestation
C = {'analytical_screen': 'done', 'lab_or_expert_review': 'ok'}

for name, p in (('A genuine', A), ('B false claim', B), ('C vacuous', C)):
    print(name, '-> accepted:', verify(p))
print('Payload B is refuted by n =', counter, '(composite odd), yet accepted by the spec-defined check')
assert verify(A) and verify(B) and verify(C)
print('PROOF: spec cannot distinguish true, false, and vacuous submissions; no thresholds, no target, no reference data.')
