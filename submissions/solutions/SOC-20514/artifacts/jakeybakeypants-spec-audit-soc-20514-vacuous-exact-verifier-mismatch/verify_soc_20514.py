from fractions import Fraction

TITLE = 'Russian Cinema for Children and Adolescents. Unsolved Problems'
SUBFIELD = 'International Trade'
CRITERIA = ('Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification '
            'with zero approximation, submitted via reproducible PR.')

TRADE_LEXICON = {'trade', 'tariff', 'export', 'import', 'exports', 'imports', 'customs',
                 'gravity', 'comparative', 'advantage', 'balance', 'currency', 'commerce',
                 'protectionism', 'wto', 'duty', 'duties'}
CINEMA_LEXICON = {'cinema', 'film', 'films', 'movie', 'children', 'adolescents', 'russian'}


def tokens(text):
    out = set()
    for raw in text.lower().replace('.', ' ').replace(',', ' ').split():
        out.add(raw.strip())
    return out


tt = tokens(TITLE)
trade_hits = sorted(tt & TRADE_LEXICON)
cinema_hits = sorted(tt & CINEMA_LEXICON)
print('title tokens:', sorted(tt))
print('overlap with International Trade lexicon:', trade_hits, len(trade_hits))
print('overlap with cinema/youth lexicon:', cinema_hits, len(cinema_hits))
assert len(trade_hits) == 0
assert len(cinema_hits) >= 4


def literal_exact_verifier(payload):
    # Literal implementation of the stated criteria: the payload must carry an exact
    # rational value (zero approximation). The spec supplies no target quantity,
    # no objective, no statement to formalize, so nothing else can be checked.
    claim = payload.get('claim')
    if not isinstance(claim, str):
        return False
    try:
        num, den = claim.split('/')
        Fraction(int(num), int(den))
    except Exception:
        return False
    return True


payloads = [
    {'claim': '0/1'},
    {'claim': '1/1'},
    {'claim': '22/7'},
    {'claim': '-5/3'},
    {'claim': '123456789/1'},
]
results = [literal_exact_verifier(p) for p in payloads]
distinct_values = {Fraction(*[int(x) for x in p['claim'].split('/')]) for p in payloads}
print('mutually contradictory exact claims accepted:', sum(results), 'of', len(payloads))
print('distinct accepted values:', sorted(distinct_values))
assert all(results)
assert len(distinct_values) == len(payloads)

# Non-identifiability: the acceptance set is all rationals, so it carries no
# information about the source paper (a humanities survey of Russian children's cinema).
assert 'target' not in CRITERIA.lower() and 'value' not in CRITERIA.lower().replace('numeric', '')
print('tier1_formal + exact_numeric_verifier on a non-mathematical humanities survey:')
print('  verifier accepts every rational; no payload can be tied to the source paper')
print('PROOF COMPLETE')
