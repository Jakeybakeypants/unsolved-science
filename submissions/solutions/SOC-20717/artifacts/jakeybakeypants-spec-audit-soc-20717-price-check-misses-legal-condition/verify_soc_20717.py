from collections import Counter, defaultdict


def price_evidence(advertised_prices, checkout_trials):
    return advertised_prices, checkout_trials


def reported_savings(evidence):
    (own, rival), _ = evidence
    return rival - own


def confirms_price_claim(evidence):
    _, trials = evidence
    return all(rival - own == reported_savings(evidence) for own, rival in trials)


# Fixtures stipulate the products' ordinary uses. The reference label is
# for Article 3a(1)(b) alone, not overall legality.
uses = {
    'detergent A': 'washing clothes',
    'detergent B': 'washing clothes',
    'bicycle inner tube': 'holding air inside a bicycle tire',
}
labels_by_evidence = defaultdict(Counter)
confirmed = 0
false_accepts = 0
n = 0
for i in range(64):
    prices = 400 + 5 * i, 650 + 8 * i
    for rival_product in ('detergent B', 'bicycle inner tube'):
        # Each rival product actually sells at the displayed rival price.
        evidence = price_evidence(prices, (prices,) * 20)
        clause_b = uses['detergent A'] == uses[rival_product]
        confirmed_price = confirms_price_claim(evidence)
        labels_by_evidence[evidence][clause_b] += 1
        confirmed += confirmed_price
        false_accepts += confirmed_price and not clause_b
        n += 1

assert len(labels_by_evidence) == 64
assert all(counts[True] == counts[False] == 1 for counts in labels_by_evidence.values())
best = sum(max(counts.values()) for counts in labels_by_evidence.values())
assert (confirmed, false_accepts, best, n) == (128, 64, 64, 128)
print(f'Exact agreement between advertised savings and checkout measurements: {confirmed}/{n}')
print(f'Ads passing the price protocol but failing Article 3a(1)(b): {false_accepts}/{n}')
print(f'Best possible clause (b) accuracy using only the recorded price evidence: {best}/{n} = {best/n:.1%}')
