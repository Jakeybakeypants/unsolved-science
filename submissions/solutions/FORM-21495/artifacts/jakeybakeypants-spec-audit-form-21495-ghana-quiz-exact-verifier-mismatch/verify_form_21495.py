import math
import random
from fractions import Fraction

# FORM-21495: 'Can an AI win Ghana's National Science and Maths Quiz?'
# Catalog verification: tier1_formal / exact_numeric_verifier,
# 'Formal proof or exact algebraic/numeric verification with zero approximation'.
# The target property (winning a live quiz) is an empirical, stochastic, opponent-dependent event.
# Stdlib only.

N = 40                 # questions in a toy quiz round
P_AI = Fraction(3, 5)  # AI per-question accuracy (weaker)
P_HU = Fraction(7, 10) # human team per-question accuracy (stronger)

def binom_pmf(n, p):
    return [math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1)]

# 1) Exact win probability is strictly between 0 and 1, so no exact proof or
#    numeric check can certify 'the AI wins' or 'cannot win'.
pa = binom_pmf(N, P_AI)
ph = binom_pmf(N, P_HU)
p_win = sum(pa[a] * ph[h] for a in range(N + 1) for h in range(a))
p_tie = sum(pa[k] * ph[k] for k in range(N + 1))
print('Exact P(AI wins) as Fraction is not 0 or 1; float value = %.6f' % float(p_win))
print('Exact P(tie) = %.6f' % float(p_tie))
assert 0 < p_win < 1
assert float(P_AI) < float(P_HU)

# 2) Fixed-seed overfitting: a weaker AI 'wins' under many seeds.
#    A contributor can report any winning seed as a reproducible result.
def play(seed):
    rng = random.Random(seed)
    a = sum(rng.random() < 0.6 for _ in range(N))
    h = sum(rng.random() < 0.7 for _ in range(N))
    return a, h

wins = [s for s in range(2000) if (lambda r: r[0] > r[1])(play(s))]
first = wins[0]
print('Seeds 0-1999 where the WEAKER AI beats the stronger team: %d (%.1f%%)' % (len(wins), 100 * len(wins) / 2000))
print('First winning seed = %d, scores AI/human = %s' % (first, play(first)))
assert len(wins) > 50

# 3) Memorization: the spec names no held-out question set, so a lookup table
#    'wins' any fixed public quiz with zero real ability.
rng = random.Random(0)
public_key = [rng.randrange(4) for _ in range(N)]  # 4-option MCQ answers
memorizer_public = sum(public_key[i] == public_key[i] for i in range(N)) / N

fresh_scores = []
rng2 = random.Random(12345)
for _ in range(2000):
    fresh_key = [rng2.randrange(4) for _ in range(N)]
    fresh_scores.append(sum(public_key[i] == fresh_key[i] for i in range(N)) / N)
memorizer_fresh = sum(fresh_scores) / len(fresh_scores)
print('Lookup-table memorizer accuracy on fixed public set = %.3f' % memorizer_public)
print('Same memorizer on fresh questions = %.3f (chance = 0.25)' % memorizer_fresh)
assert memorizer_public == 1.0
assert memorizer_fresh < 0.30

# 4) Tier/adapter mismatch summary.
print('PROOF: win probability is a non-degenerate rational (not decidable by exact/formal check), '
      'fixed-seed results are gameable, and public-set memorization scores 100%.')
