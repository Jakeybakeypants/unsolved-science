from fractions import Fraction

ROLES = ('director', 'officer')
FACT_PATTERNS = range(10)


def same_standard(role, facts):
    return int(facts >= 5)


def different_standards(role, facts):
    threshold = 6 if role == 'officer' else 5
    return int(facts >= threshold)


def observed_cases(rule):
    return [
        (role, facts, repetition, rule(role, facts))
        for role in ROLES
        for facts in FACT_PATTERNS
        if (role, facts) != ('officer', 5)
        for repetition in range(100)
    ]


def accuracy(rule, cases):
    return Fraction(sum(rule(role, facts) == breach for role, facts, _, breach in cases), len(cases))


cases = observed_cases(same_standard)
assert cases == observed_cases(different_standards)
training = [case for case in cases if case[2] % 5 != 0]
held_out = [case for case in cases if case[2] % 5 == 0]
assert len(training) == 1520 and len(held_out) == 380
print(f'Identical observed records in both worlds: {len(cases)}')
for rule in (same_standard, different_standards):
    train_score = accuracy(rule, training)
    test_score = accuracy(rule, held_out)
    assert train_score == test_score == 1
    disagreements = [facts for facts in FACT_PATTERNS if rule('director', facts) != rule('officer', facts)]
    expected = [] if rule is same_standard else [5]
    assert disagreements == expected
    print(f'{rule.__name__}: train={train_score:.0%}, held-out={test_score:.0%}, matched role disagreements={len(disagreements)}/10')
    print(f'  Boundary pattern 5 breach finding: director={rule("director", 5)}, officer={rule("officer", 5)}')
