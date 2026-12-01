def union_citizen(nationality, residence):
    return int(nationality == 'Spain')


def french_municipal_right(nationality, residence):
    return int(nationality == 'Spain' and residence == 'France')


def score(rule, cases):
    return sum(rule(nationality, residence) == label for nationality, residence, label in cases)


# Fixed at year-end 2013. Each adult has only the listed nationality.
# French residents meet the ordinary French municipal voter conditions
# apart from nationality. The labels encode Article 20 legal status.
screen = [('Spain', 'France', 1), ('Canada', 'France', 0), ('Canada', 'Canada', 0)]
challenge = [('Spain', 'Canada', 1)]
full = screen + challenge

for name, rule in [('Article 20 status', union_citizen), ('Article 22 French municipal right proxy', french_municipal_right)]:
    print(f'{name}: screen {score(rule, screen)}/{len(screen)}; challenge {score(rule, challenge)}/{len(challenge)}; full grid {score(rule, full)}/{len(full)}')

assert score(union_citizen, screen) == score(french_municipal_right, screen) == 3
assert score(union_citizen, full) == 4
assert score(french_municipal_right, full) == 3
print('Decisive case: a Spanish national resident in Canada retains Union citizenship but has no Article 22 right to vote in French municipal elections.')
print('The screen gives both rules 100 percent; the omitted case separates them by 100 percentage points on that stratum.')
