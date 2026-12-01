from fractions import Fraction

# Each row lists counts by potential crash outcomes (Y0, Y1).
# Row 0 contains untreated trips; row 1 contains treated trips.
TYPES = ((0, 0), (0, 1), (1, 0), (1, 1))
BENEFICIAL = ((980, 0, 10, 10), (980, 0, 10, 10))
HARMFUL = ((968, 12, 0, 20), (990, 8, 0, 2))


def observed(world):
    return tuple(
        tuple(sum(n for n, y in zip(row, TYPES) if y[a] == outcome)
              for outcome in (0, 1))
        for a, row in enumerate(world)
    )


def policy_risk(world, a):
    total = sum(sum(row) for row in world)
    crashes = sum(n * y[a] for row in world for n, y in zip(row, TYPES))
    return Fraction(crashes, total)


obs = observed(BENEFICIAL)
assert obs == observed(HARMFUL) == ((980, 20), (990, 10))
r0, r1 = (Fraction(row[1], sum(row)) for row in obs)
apparent = r1 - r0
assert apparent == Fraction(-1, 100)
print(f'Identical observed counts (no crash, crash): {obs}')
print(f'Exact observed risks: untreated={r0}, treated={r1}, difference={apparent}')
effects = []
for label, world in (('Beneficial', BENEFICIAL), ('Harmful', HARMFUL)):
    risk0, risk1 = (policy_risk(world, a) for a in (0, 1))
    effect = risk1 - risk0
    effects.append(effect)
    print(f'{label} world: treat-none risk={risk0}, treat-all risk={risk1}, causal difference={effect}')
assert effects == [Fraction(-1, 100), Fraction(1, 100)]
print('PROOF: Identical exact observables support opposite causal effect signs.')