from collections import Counter
from fractions import Fraction

TOPICS = ('price', 'service')


def response(*mentions):
    assert len(mentions) <= 8
    slots = mentions + ('neutral',) * (8 - len(mentions))
    tokens = ['pad'] * 4
    for slot in slots:
        tokens.append(slot)
        tokens.extend(['pad'] * 4)
    return tuple(tokens)


def pooled_ngrams(corpus, n):
    return Counter(row[i:i+n] for row in corpus for i in range(len(row) - n + 1))


def respondent_prevalence(corpus, topic):
    return Fraction(sum(topic in row for row in corpus), len(corpus))


def winner(scores):
    assert len(set(scores.values())) == len(scores)
    return max(scores, key=scores.get)


a = [response(*(['price'] * 8))] + [response('service')] * 4 + [response()] * 3
b = [response('price', *(['service'] * 4))] + [response('price')] * 7
assert len(a) == len(b) == 8
assert {len(row) for row in a + b} == {44}
for n in range(1, 6):
    left, right = pooled_ngrams(a, n), pooled_ngrams(b, n)
    distance = sum(abs(left[key] - right[key]) for key in left.keys() | right.keys())
    assert distance == 0
    print(f'Order {n}: pooled n-gram L1 distance = {distance}; windows per corpus = {sum(left.values())}')

for name, corpus in [('A', a), ('B', b)]:
    unigrams = pooled_ngrams(corpus, 1)
    counts = {topic: unigrams[(topic,)] for topic in TOPICS}
    shares = {topic: Fraction(count, sum(counts.values())) for topic, count in counts.items()}
    prevalence = {topic: respondent_prevalence(corpus, topic) for topic in TOPICS}
    assert counts == {'price': 8, 'service': 4}
    assert winner(shares) == 'price'
    assert winner(prevalence) == ('service' if name == 'A' else 'price')
    print(f'Corpus {name}: mention shares price={shares["price"]}, service={shares["service"]}; winner={winner(shares)}')
    print(f'Corpus {name}: respondent prevalence price={prevalence["price"]}, service={prevalence["service"]}; winner={winner(prevalence)}')

low = respondent_prevalence(a, 'price')
high = respondent_prevalence(b, 'price')
bound = (high - low) / 2
assert bound == Fraction(7, 16)
print(f'Any single price-prevalence estimate based only on these identical pooled features has worst-case absolute error at least {bound}.')