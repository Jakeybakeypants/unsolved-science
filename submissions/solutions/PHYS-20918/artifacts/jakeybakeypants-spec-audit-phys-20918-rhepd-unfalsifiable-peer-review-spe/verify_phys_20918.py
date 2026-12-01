import math

# Stdlib only (no numpy needed).
# Spec fields copied from the PHYS-20918 catalog entry.
SPEC = {
    'title': 'Reflection High-Energy Positron Diffraction: Solved and Unsolved Problems',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20918',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'statement': 'Peer-reviewed open frontier (2001, 3 citations) in Engineering > Materials Science & Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

print('=== Part 1: static audit of the verification block ===')
crit = SPEC['criteria']
has_digit = any(ch.isdigit() for ch in crit)
has_or_branch = ' or ' in crit
print('criteria contains any numeric threshold/tolerance:', has_digit)
print('criteria lets "expert review" substitute for lab confirmation ("or"):', has_or_branch)
print('verifier is pending placeholder:', 'pending' in SPEC['verifier_repo'])
for kw in ['rocking', 'angle', 'energy', 'potential', 'tolerance', 'R-factor', 'rms', 'eV', 'keV']:
    print('  statement/criteria mention %-10s : %s' % (kw, kw.lower() in (crit + SPEC['statement']).lower()))
assert (not has_digit) and has_or_branch

print()
print('=== Part 2: unidentifiability of the RHEPD observable ===')
# Kinematic RHEPD rocking-curve model with a mean inner potential V0 (positrons see
# a repulsive, positive V0; electrons an attractive one):
#   sin^2(theta_n) = (n*lam/(2*d))^2 + V0/E
# Peak positions depend on the layer spacing d and on V0, and V0 is not
# specified anywhere in the problem.
E = 10000.0   # eV beam energy (typical RHEPD, not fixed by the spec)
lam = 12.2643 / math.sqrt(E * (1.0 + 0.97848e-6 * E))  # Angstrom
d0, V0_true = 1.36, 12.0

def s2(n, d, V0):
    return (n * lam / (2 * d)) ** 2 + V0 / E

def theta(n, d, V0):
    return math.degrees(math.asin(math.sqrt(s2(n, d, V0))))

t1 = theta(1, d0, V0_true)
print('lambda = %.5f A; reference d0 = %.3f A, V0 = %.1f eV -> first peak at %.4f deg' % (lam, d0, V0_true, t1))

print()
print('Single-peak check: V0 sets (and sign, electron-like vs positron-like) that reproduce the SAME peak angle')
y1 = s2(1, d0, V0_true)
ds = []
for V0 in [-12.0, 0.0, 12.0, 24.0]:
    a = y1 - V0 / E
    assert a > 0
    d = lam / (2 * math.sqrt(a))
    ds.append(d)
    print('  V0 = %6.1f eV -> required d = %.4f A -> peak = %.6f deg (target %.6f)' % (V0, d, theta(1, d, V0), t1))
    assert abs(theta(1, d, V0) - t1) < 1e-9
spread = (max(ds) - min(ds)) / d0 * 100
print('Spread of d consistent with ONE reported peak: %.1f%% of d0' % spread)
assert spread > 40

print()
print('Multi-order check with an unspecified angular tolerance (V0 refit, d least-squares, orders 1-3)')
peaks = [s2(n, d0, V0_true) for n in (1, 2, 3)]

def worst_residual_deg(V0):
    ys = [p - V0 / E for p in peaks]
    a = sum((n ** 2) * y for n, y in zip((1, 2, 3), ys)) / sum(n ** 4 for n in (1, 2, 3))
    if a <= 0:
        return 99.0
    d = lam / (2 * math.sqrt(a))
    worst = 0.0
    for n in (1, 2, 3):
        sq = (n * lam / (2 * d)) ** 2 + V0 / E
        if sq <= 0 or sq >= 1:
            return 99.0
        worst = max(worst, abs(math.degrees(math.asin(math.sqrt(sq))) - theta(n, d0, V0_true)))
    return worst

for tol in (0.05, 0.25, 0.5, 1.0):
    ok = [v / 2.0 for v in range(-80, 161) if worst_residual_deg(v / 2.0) <= tol]
    if ok:
        print('  tolerance %.2f deg -> V0 in [%.1f, %.1f] eV acceptable (%d grid points)' % (tol, min(ok), max(ok), len(ok)))
    else:
        print('  tolerance %.2f deg -> none' % tol)
    assert 12.0 in ok

print()
print('RESULT: the spec fixes no observable, energy, V0 convention, tolerance or acceptance metric.')
print('One peak does not identify d versus V0 (and the positron/electron sign), and the')
print('"expert review" branch lets a claim pass with no numeric check at all.')
print('LOOPHOLE CONFIRMED')
