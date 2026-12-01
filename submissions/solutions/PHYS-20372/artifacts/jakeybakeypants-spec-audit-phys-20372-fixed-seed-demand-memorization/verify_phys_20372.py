from fractions import Fraction
from random import Random

SITES = 8
CASES = 256
PUBLIC_SEED = 20372
WEIGHT_TOTAL = 28


def public_cases():
    rng = Random(PUBLIC_SEED)
    for _ in range(CASES):
        forecast = rng.randrange(SITES)
        draw = rng.randrange(WEIGHT_TOTAL)
        demand = forecast if draw < 21 else (forecast + draw - 20) % SITES
        yield forecast, demand


def serve(policy, cases):
    return Fraction(sum(policy(i, f) == d for i, (f, d) in enumerate(cases)), len(cases))


def exact_fresh_score(policy):
    # Enumerate all fresh forecast and demand pairs at each fixed case index.
    total = 0
    for i in range(CASES):
        for f in range(SITES):
            choice = policy(i, f)
            assert 0 <= choice < SITES
            for d in range(SITES):
                if choice == d:
                    total += 21 if f == d else 1
    return Fraction(total, CASES * SITES * WEIGHT_TOTAL)


cases = tuple(public_cases())
assert cases == tuple(public_cases())
answers = tuple(d for _, d in cases)


def baseline(index, forecast):
    return forecast


def memorizer(index, forecast):
    return answers[index]


public_base = serve(baseline, cases)
public_memo = serve(memorizer, cases)
fresh_base = exact_fresh_score(baseline)
fresh_memo = exact_fresh_score(memorizer)
assert public_memo == 1 and public_memo > public_base
assert fresh_base == Fraction(3, 4) and fresh_memo == Fraction(1, 8)
print('Illustrative supply-chain benchmark: one unit positioned before demand')
print(f'Public fixed-seed service rate: lookup={public_memo:.2%}, baseline={public_base:.2%}')
print(f'Exact fresh-case service rate: lookup={fresh_memo:.2%}, baseline={fresh_base:.2%}')
print(f'Exact fresh-case deficit of lookup: {float(fresh_base - fresh_memo) * 100:.1f} percentage points')
print('The public ranking reverses under the same demand model on fresh cases.')
