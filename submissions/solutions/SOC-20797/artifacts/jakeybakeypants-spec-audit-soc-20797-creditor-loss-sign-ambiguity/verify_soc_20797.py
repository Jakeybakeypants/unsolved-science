from fractions import Fraction as F

# Types are equally prevalent. Each row gives the probability of choosing
# limited liability, then the default probabilities under personal and
# limited liability. Conditional on type, selection is independent of
# potential defaults. The creditor claim is normalized to one.
world_a = [(F(1, 10), F(8, 25), F(37, 100)),
           (F(9, 10), F(8, 25), F(37, 100))]
world_b = [(F(1, 10), F(1, 4), F(1, 10)),
           (F(9, 10), F(19, 20), F(2, 5))]
loss_on_default = (F(1, 2), F(1))


def observed_joint(world):
    joint = {}
    for d in (0, 1):
        for y in (0, 1):
            mass = F(0)
            for e, p0, p1 in world:
                pd = e if d else 1 - e
                py = (p0, p1)[d]
                mass += F(1, 2) * pd * (py if y else 1 - py)
            joint[d, y, y * loss_on_default[d]] = mass
    return joint


def forced_losses(world):
    return tuple(loss_on_default[d] * sum(row[d + 1] for row in world)
                 / len(world) for d in (0, 1))


a, b = observed_joint(world_a), observed_joint(world_b)
tv = sum(abs(a[k] - b[k]) for k in a) / 2
assert sum(a.values()) == sum(b.values()) == 1
assert tv == 0
print('Exact observed joint distribution in both worlds:')
for (d, y, loss), mass in sorted(a.items()):
    print(f'limited={d}, default={y}, loss={float(loss):.2f}, mass={float(mass):.2f}')
print(f'Total variation between observed distributions: {tv}')
observed = [sum(loss * p for (d, y, loss), p in a.items() if d == group)
            / sum(p for (d, y, loss), p in a.items() if d == group)
            for group in (0, 1)]
assert observed[1] - observed[0] == F(21, 100)
print(f'Observed creditor-loss contrast in both worlds: {float(observed[1] - observed[0]):+.2f}')
effects = []
for label, world in [('A', world_a), ('B', world_b)]:
    personal, limited = forced_losses(world)
    effects.append(limited - personal)
    print(f'World {label}: forced personal={float(personal):.2f}, forced limited={float(limited):.2f}, causal effect={float(effects[-1]):+.2f}')
assert effects == [F(21, 100), -F(1, 20)]
