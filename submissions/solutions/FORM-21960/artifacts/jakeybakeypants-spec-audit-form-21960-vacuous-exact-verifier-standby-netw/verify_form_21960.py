from fractions import Fraction
import math

# Spec facts copied from the FORM-21960 catalog entry.
SPEC = {
    'title': 'Open questions on standby and networked standby',
    'field': 'Computer Science',
    'subfield': 'Systems & Networking',
    'statement': 'Peer-reviewed open frontier (2012, 0 citations) in Computer Science > Systems & Networking. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

def literal_verifier(payload):
    # Faithful implementation of the criteria as written: exact (zero-approximation)
    # rational check of a claimed identity. Nothing in the spec says WHICH quantity,
    # so there is no reference value that could be checked against.
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs

# Three payloads unrelated to standby / networked standby / power / protocols.
payloads = {
    'trivial_arithmetic': {'lhs': '1/2 + 1/3', 'rhs': '5/6'},
    'unrelated_number_theory': {'lhs': '7*13', 'rhs': '91'},
    'fake_standby_power': {'lhs': '0.5', 'rhs': '1/2'},
}

def to_frac(s):
    # tiny exact parser for the demo: sums, products, decimals, fractions
    s = s.replace(' ', '')
    total = Fraction(0)
    for term in s.split('+'):
        prod = Fraction(1)
        for f in term.split('*'):
            prod *= Fraction(f)
        total += prod
    return total

def run(payload):
    return literal_verifier({k: to_frac(v) for k, v in payload.items()})

print('Spec tier/adapter:', SPEC['tier'], '/', SPEC['adapter'])
results = {}
for name, p in payloads.items():
    results[name] = run(p)
    print(f'{name:26s} accepted={results[name]}')

# Identifiability: count concrete, checkable parameters the spec supplies.
concrete_markers = ['W', 'watt', 'mW', 'ms', 'protocol', 'ACPI', 'wake', 'threshold',
                    'bound', 'theorem', 'lemma', 'conjecture', 'state machine', 'equation']
text = SPEC['statement'] + ' ' + SPEC['criteria'] + ' ' + SPEC['title']
found = [m for m in concrete_markers if (' ' + m.lower() + ' ') in (' ' + text.lower() + ' ')]
print('concrete problem markers found in spec:', found)

# Domain mismatch: standby power is an empirical measurement (real-valued, noisy);
# an exact zero-approximation criterion cannot apply to measured watts.
measured_watts = [0.52, 0.49, 0.51]
mean = sum(measured_watts) / len(measured_watts)
exact_ok = Fraction(mean).limit_denominator(10**6) == Fraction(1, 2)
print('mean measured standby W =', round(mean, 6), '-> exact equals 1/2?', exact_ok,
      '(float mean not exactly representable; exactness is ill-defined for measurements)')
print('exact float equality 0.1+0.2==0.3:', 0.1 + 0.2 == 0.3, 'abs diff', abs(0.1 + 0.2 - 0.3) < 1e-12)

assert all(results.values())
assert found == []
print('PROOF: all unrelated exact claims are accepted; spec names no target quantity, so')
print('the verifier cannot distinguish a real result from a vacuous one.')
