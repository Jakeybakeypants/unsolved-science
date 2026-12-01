from fractions import Fraction

# FORM-21788: 'E-Learning Courses Evaluation on the Basis of Trainees Feedback on Open Questions Text Analysis'
# Catalog: tier1_formal / exact_numeric_verifier / 'Formal proof or exact algebraic/numeric
# verification with zero approximation'. The underlying task is empirical text analysis.
# This script (1) shows that the catalog criteria contain no problem-specific target, so any
# exact identity satisfies them, and (2) shows that the empirical task has no unique exact
# ground truth: equally defensible scoring conventions give different course rankings.

# ---- Part 1: criteria are vacuous with respect to the problem ----
def criteria_only_exact_check(claim_lhs, claim_rhs):
    # Models the literal criteria text: exact rational arithmetic, zero approximation.
    return claim_lhs == claim_rhs

trivial = criteria_only_exact_check(Fraction(1, 3) + Fraction(2, 3), Fraction(1))
print('Part 1: unrelated exact identity 1/3+2/3==1 satisfies the literal criteria:', trivial)

# ---- Part 2: no identifiable exact target for course evaluation from free text ----
POS = {'good', 'great', 'useful', 'clear', 'helpful'}
NEG = {'bad', 'boring', 'confusing', 'slow', 'poor'}
NEGATORS = {'not', 'never'}

courses = {
    'A': ['not boring', 'not bad', 'not confusing'],
    'B': ['good', 'good', 'bad'],
    'C': ['clear and helpful and useful lesson with great examples', 'boring'],
}

def score_comment(text, negation_aware):
    toks = text.lower().split()
    s = 0
    for i, t in enumerate(toks):
        v = 1 if t in POS else (-1 if t in NEG else 0)
        if v and negation_aware and i > 0 and toks[i - 1] in NEGATORS:
            v = -v
        s += v
    return s, len(toks)

def course_score(comments, negation_aware, per_token):
    tot = 0
    ntok = 0
    for c in comments:
        s, n = score_comment(c, negation_aware)
        tot += s
        ntok += n
    denom = ntok if per_token else len(comments)
    return Fraction(tot, denom)

methods = {
    'naive_per_comment': (False, False),
    'negation_aware_per_comment': (True, False),
    'naive_per_token': (False, True),
}

rankings = {}
for name, (neg, tok) in methods.items():
    scores = {k: course_score(v, neg, tok) for k, v in courses.items()}
    order = sorted(scores, key=lambda k: -scores[k])
    rankings[name] = tuple(order)
    print(name, {k: str(v) for k, v in scores.items()}, 'ranking:', ' > '.join(order))

distinct = set(rankings.values())
print('Number of distinct exact rankings from the same data:', len(distinct))
assert trivial
assert len(distinct) == 3
print('PROOF: every method is exact (Fraction arithmetic, zero approximation) yet the rankings')
print('disagree, so the catalog gives no way to identify the correct course evaluation, and')
print('an unrelated exact identity satisfies the stated tier1 criteria.')
