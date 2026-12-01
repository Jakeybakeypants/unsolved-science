from fractions import Fraction

# Each index represents the same applicant in both schedules.
# None means no license is offered. All other license terms are identical.
budgets = [3] * 20 + [1] * 50 + [0] * 30
schedules = {
    'A': [0] * 10 + [1] * 60 + [None] * 30,
    'B': [3] * 20 + [0] * 40 + [None] * 40,
}

def measure(offers, fee_cap=None):
    assert len(offers) == len(budgets)
    affordable = [fee for fee, budget in zip(offers, budgets, strict=True)
                  if fee is not None and fee <= budget]
    count = sum(fee_cap is None or fee <= fee_cap for fee in affordable)
    return count, Fraction(count, len(budgets)), sum(affordable)

results = {}
for name, offers in schedules.items():
    reach, reach_share, revenue = measure(offers)
    free, free_share, _ = measure(offers, fee_cap=0)
    results[name] = (reach, free, revenue)
    print(f'{name}: affordable reach = {reach}/100 ({reach_share}); zero-fee reach = {free}/100 ({free_share}); receipts at full affordable uptake = {revenue}')

assert results == {'A': (70, 10, 60), 'B': (60, 40, 60)}
for label, index in [('affordable reach', 0), ('zero-fee reach', 1)]:
    gap = results['A'][index] - results['B'][index]
    winner = 'A' if gap > 0 else 'B'
    print(f'{label}: A minus B = {gap:+d} percentage points; winner = {winner}')

assert results['A'][0] > results['B'][0]
assert results['A'][1] < results['B'][1]
print('Exact ranking reversal on identical applicants and offers; no rounding or sampling.')
