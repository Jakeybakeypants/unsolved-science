from fractions import Fraction as F

# Literal model of the PHYS-21007 criteria: "exact algebraic/numeric verification
# with zero approximation". The spec defines no target quantity, no reference
# value, no claim schema and no link between a payload and the source paper.
# So the only checkable content of a payload is whether its own exact
# equalities hold.

def mock_exact_verifier(payload):
    claims = payload.get('claims', [])
    if not claims:
        return False
    for lhs, rhs in claims:
        if F(lhs) != F(rhs):
            return False
    return True

# Payload 1: a null-content trivial identity, unrelated to physics.
trivial = {'thesis': 'none', 'claims': [('1/1 + 1/1', '2')] if False else [('2', '2')]}

# Payload 2: exact Bohr-model energy ratios (a quantum result), in Hartree.
bohr = {'thesis': 'Quantum theory is a genius invention',
        'claims': [(str(F(-1, 2) / n**2), str(F(-1, 2 * n * n))) for n in range(1, 8)]}

# Payload 3: the SAME verified arithmetic, opposite thesis.
bohr_opposite = {'thesis': 'Quantum theory only proves our classical knowledge is unsatisfactory',
                 'claims': bohr['claims']}

# Payload 4: classical identity (kinetic energy p^2/2m = m v^2/2 at rational values).
m, v = F(3, 7), F(5, 11)
classical = {'thesis': 'Classical physics suffices',
             'claims': [(str((m * v) ** 2 / (2 * m)), str(m * v * v / 2))]}

# Payload 5: exact SI-2019 defined constants (h and c are exact by definition).
si = {'thesis': 'unrelated', 'claims': [(str(F('6.62607015e-34') * F(299792458)),
                                          str(F(662607015, 10**8) * F(10) ** -34 * 299792458))]}

# Payload 6: a genuinely false claim, to show the verifier is not trivially accept-all.
bad = {'thesis': 'x', 'claims': [('1', '2')]}

results = {}
for name, p in [('trivial', trivial), ('bohr', bohr), ('bohr_opposite_thesis', bohr_opposite),
                ('classical', classical), ('si_constants', si), ('false_claim', bad)]:
    results[name] = mock_exact_verifier(p)
    print(f'{name:22s} thesis={p["thesis"][:45]!r:50s} accepted={results[name]}')

# Quantitative proof 1: verdict is independent of the thesis (contradictory theses, same verdict).
assert results['bohr'] == results['bohr_opposite_thesis'] == True
print('Contradictory theses about the problem title get identical ACCEPT verdicts.')

# Quantitative proof 2: a trivial payload with no physics passes.
assert results['trivial'] is True
print('A payload with the single claim 2 == 2 passes the exact check.')

# Quantitative proof 3: acceptance is decided purely by internal arithmetic.
accepted = sum(1 for k, v_ in results.items() if v_)
print(f'{accepted}/{len(results)} payloads accepted; only the arithmetically false one rejected.')

# Metadata mismatch: title is about quantum vs classical foundations, not astrophysics/cosmology.
title = 'quantum theory genius invention proof unsatisfactory knowledge classic physics'
astro_terms = ['cosmolog', 'galax', 'stellar', 'dark matter', 'redshift', 'astro', 'black hole']
hits = [t for t in astro_terms if t in title]
print('Astrophysics/cosmology terms in title:', len(hits))
assert len(hits) == 0
print('RESULT: spec has no problem-specific verifiable target; exact verifier is vacuous.')
