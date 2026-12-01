from fractions import Fraction

L = 7
STATES = [(x, y) for x in range(L) for y in range(L)]


def audit(correlation):
    # Equal-charge ions on separate periodic channels. Each event has its reverse.
    events = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1),
              (1, correlation, 99), (-1, -correlation, 99)]
    rates = {}
    for x, y in STATES:
        state = (x, y)
        for dx, dy, rate in events:
            target = ((x + dx) % L, (y + dy) % L)
            edge = (state, target)
            rates[edge] = rates.get(edge, 0) + rate
    assert all(rates.get((t, s), 0) == r for (s, t), r in rates.items())
    # Independent nearest-neighbor hops connect the full product state space.
    for x, y in STATES:
        assert rates[((x, y), ((x + 1) % L, y))] == 1
        assert rates[((x, y), (x, (y + 1) % L))] == 1
    # Use unwrapped event increments, not differences of wrapped positions.
    # Constant marked-event rates imply independent Poisson counts by event type.
    marginals = []
    for ion in (0, 1):
        jump_rates = {d: sum(e[2] for e in events if e[ion] == d) for d in (-1, 1)}
        assert jump_rates == {-1: 100, 1: 100}
        marginals.append(Fraction(sum(r * d * d for d, r in jump_rates.items()), 2))
    assert all(sum(e[2] * e[i] for e in events) == 0 for i in (0, 1))
    charge_diffusion = Fraction(sum(r * (dx + dy)**2 for dx, dy, r in events), 4)
    return tuple(marginals), charge_diffusion


same = audit(1)
opposite = audit(-1)
assert same == ((100, 100), 199)
assert opposite == ((100, 100), 1)
print('Both models are irreducible and reversible with the same uniform equilibrium.')
print('Both tagged ions have identical unwrapped path laws: rates 100 left and 100 right.')
print(f'Tracer diffusion per ion: {same[0][0]} in both models.')
print(f'Collective charge diffusion per ion: {same[1]} versus {opposite[1]}.')
print(f'Conductivity ratio at fixed charge, density and temperature: {same[1] / opposite[1]}x.')
