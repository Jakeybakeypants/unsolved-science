from fractions import Fraction as F
from itertools import product

# A: adoption of an accountability rule. Y: unresolved verified harm.
# R: timely disclosure. U: unobserved baseline risk, equally likely 0 or 1.
# Rows are U values; columns are A values, ordered 0 then 1.
adoption = (F(3, 4), F(1, 4))
disclosure = (F(3, 10), F(7, 10))
worlds = {
    'benefit': ((F(3, 5), F(2, 5)), (F(3, 5), F(2, 5))),
    'harm': ((F(3, 20), F(1, 4)), (F(3, 4), F(17, 20))),
}


def bernoulli(bit, probability):
    return probability if bit else 1 - probability


def observed_table(risk):
    return {
        (a, y, r): sum(
            F(1, 2) * bernoulli(a, adoption[u])
            * bernoulli(y, risk[u][a]) * bernoulli(r, disclosure[a])
            for u in (0, 1)
        )
        for a, y, r in product((0, 1), repeat=3)
    }


def observed_risk(table, a):
    return sum(table[a, 1, r] for r in (0, 1)) / sum(
        table[a, y, r] for y, r in product((0, 1), repeat=2)
    )


def intervention_risk(risk, a):
    return sum(row[a] for row in risk) / 2


tables = {name: observed_table(risk) for name, risk in worlds.items()}
assert all(sum(table.values()) == 1 for table in tables.values())
assert tables['benefit'] == tables['harm']
table = tables['benefit']
tv = sum(abs(table[k] - tables['harm'][k]) for k in table) / 2
print('Shared observational P(A, Y, R):', {k: str(v) for k, v in table.items()})
print('Exact total variation between observational laws:', tv)
association = observed_risk(table, 1) - observed_risk(table, 0)
assert association == F(-1, 5)
print('Observed harm difference, adopters minus nonadopters:', association)
proxy_effect = disclosure[1] - disclosure[0]
assert proxy_effect == F(2, 5)
print('Randomized disclosure-only test, both worlds: arm rates', *disclosure, 'effect', proxy_effect)
effects = {}
for name, risk in worlds.items():
    control, treated = (intervention_risk(risk, a) for a in (0, 1))
    effects[name] = treated - control
    print(name, 'interventional harm rates:', control, treated, 'effect:', effects[name])
assert effects == {'benefit': F(-1, 5), 'harm': F(1, 10)}
print('The same observable evidence supports opposite adoption decisions if the objective is to minimize harm.')
