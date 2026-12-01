from itertools import product

# Synthetic FY2019 proposals for four distinct items; amounts are in dollars.
# The denial flags represent congressional dispositions, not ledger entries.
AMOUNTS = tuple(i * 10_000_000 for i in (1, 2, 4, 8))
LEDGER = tuple((f'S{i}', f'D{i}', 2 * amount, amount)
               for i, amount in enumerate(AMOUNTS, start=1))


def accounting_screen(ledger):
    assert len({source for source, _, _, _ in ledger}) == len(ledger)
    total = 0
    for _, _, opening, amount in ledger:
        assert 0 < amount <= opening
        debit, credit = -amount, amount
        assert opening + debit >= 0 and debit + credit == 0
        total += amount
    return total


outcomes = {}
for denied in product((False, True), repeat=len(LEDGER)):
    dossier = tuple((row, flag) for row, flag in zip(LEDGER, denied))
    ledger = tuple(row for row, _ in dossier)
    screened = accounting_screen(ledger)
    # Measure only the amount surviving the no-denial gate, not overall legality.
    survives_gate = sum(row[3] for row, flag in dossier if not flag)
    outcomes.setdefault(ledger, set()).add((screened, survives_gate))

assert len(outcomes) == 1
pairs = next(iter(outcomes.values()))
assert {screened for screened, _ in pairs} == {150_000_000}
values = sorted(target for _, target in pairs)
assert values == list(range(0, 160_000_000, 10_000_000))
low, high = values[0], values[-1]
print(f'Distinct ledger inputs: {len(outcomes)}')
print(f'Accounting screen in every dossier: ${150_000_000:,}')
print(f'Distinct amounts surviving the no-denial gate: {len(values)}')
print(f'Same-ledger range: ${low:,} to ${high:,}')
print(f'Minimum worst-case error for any ledger-only point estimate: ${(high - low) // 2:,}')
