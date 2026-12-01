"""Exact enumeration of freely braided permutations.

A type A inversion triple is a decreasing subsequence of length three.
Every such triple is contractible. To see this, mark the entries a > b > c.
Between a and b send an entry to the left if it is below a and to the
right otherwise. Between b and c use b as the threshold. Stably reorder
this interval into the left entries, the marked triple, and the right
entries. Every pair this reordering reverses is a decreasing pair. In
particular, a right-bound entry before a left-bound entry is larger,
including across the two gaps since a > b. Adjacent descent swaps thus
realize the reordering. Sort the consecutive marked triple using a
three-swap braid, then finish the descent sort. Each swap removes exactly
one inversion, so the swaps read backwards form a reduced word witnessing
contractibility. Two different triples share an inversion exactly when
they share two entries. Their union then has size four. The four patterns
with two or more decreasing triples are 3421, 4231, 4312, and 4321.

Insert the new maximum at a cut of an avoiding permutation. The cut is
active exactly when its suffix avoids 231, 312, and 321 and the maximum
of its prefix is below every descent top of the suffix. The three suffix
patterns come from forbidden patterns with the new maximum first. The
prefix test comes from 3421, whose maximum is second. A suffix avoiding
those three patterns is a direct sum of blocks 1 and 21. Indeed its first
entry has at most one smaller entry to its right, by 312 and 321. If that
entry exists it must be immediately next, by 231. Remove the resulting
first block and repeat. Moving an active cut right by one remains active
because the crossed entry is smaller than the tops of later descent
blocks. Thus the active cuts form a final interval.

Let L be the longest active suffix length and r the longest increasing
suffix length. Every increasing suffix is active, so 1 <= r <= L.
Appending the new maximum gives (L+1,r+1). Inserting it with one entry
remaining makes the maximum and that entry the final 21 block. A cut
before the maximum is active in the child exactly when the corresponding
old cut was active and all old suffix entries preceding the last entry
were below it. Thus the new state is (L+1,1) if r >= 2 and (2,1) if r = 1.
With d >= 2 entries remaining, the maximum cannot belong to any active
suffix, since it would have to be in the final block. Any suffix after
it must be increasing since the maximum is in the prefix. This gives
(min(r,d),min(r,d)) once for each d from 2 through L. These rules count
every avoiding permutation once because deleting its maximum recovers
its unique parent.

Let a_j be the ordinary generating series for state (j,j) and u_j for
state (j+1,1). Write a(t) = sum a_j*t**j and u(t) = sum u_j*t**j, with
both sums starting at j=1. The size variable is z. Put A=a(1), U=u(1),
D=u'(1), and K=D+U/(1-z). For r<L the series for state (L,r) is
z**(r-1)*u_(L-r), since append is the unique way to reach such a state
with r>1. The transitions into states with r=1 give

    u(t) = z*a(t) + z**2*t**2*u(t)/(1-z*t) + z*t*U.

The singleton permutation and the transitions into (1,1) give
 a_1=z+z*D. For j>=2 the transitions into (j,j) give
 a_j=z*a_(j-1)+z*sum(a_l for l>=j)+z**j*K.
The mixed states with r=j contribute z**j*(D+U). Those with r>j each
contribute once per parent, giving z**(j+1)*U/(1-z). Summing yields

    (1-t+z*t**2)*a(t) = a_1*t*(1-t) + z*t**2*A
                         + K*(z*t)**2*(1-t)/(1-z*t).

At t=1 the first functional equation gives (1-2*z)*U=z*(1-z)*A.
Differentiating the second at t=1 gives z*a'(1)=A-a_1-K*z**2/(1-z).
Substitute this into the derivative of the first equation at t=1 to
obtain (1+z)*D=A-z+z*U/(1-z). These identities determine D and K from A.

Let x have zero constant term and satisfy x*(1-x)=z. The kernel in the
second equation vanishes at t=1/(1-x). Substitution and cancellation
of the nonzero series t-1 give A=(a_1+x**2*K)/(1-x). These formal series
substitutions are valid because each size coefficient is polynomial in t.
Eliminating U, D, and K gives

    A = z*(1-x**2)*(1-2*z) / H
    H = (1+z)*(1-x)*(1-2*z) - z*(1-z)**2 - x**2*(1-z+2*z**2).

Including the empty permutation, the enumerator is F=1+A+U/(1-z).
Substituting z=x*(1-x) gives F=P(x)/Q(x), where P and Q are the integer
polynomials in formula_counts. The script checks this rational formula
against the generating tree and checks the tree against direct inversion
triple enumeration and actual maximum insertions.
"""

from collections import Counter
from itertools import permutations
from math import comb


def freely_braided(word):
    used_pairs = set()
    size = len(word)
    for i in range(size):
        for j in range(i + 1, size):
            if word[i] <= word[j]:
                continue
            for k in range(j + 1, size):
                if word[j] > word[k]:
                    pairs = {(i, j), (i, k), (j, k)}
                    if used_pairs & pairs:
                        return False
                    used_pairs.update(pairs)
    return True


def active_cuts(word):
    cuts = []
    for cut in range(len(word) + 1):
        prefix_max = max(word[:cut], default=0)
        previous_top = 0
        i = cut
        while i < len(word):
            top = word[i]
            if i + 1 < len(word) and top > word[i + 1]:
                bottom = word[i + 1]
                if top <= prefix_max:
                    break
                i += 2
            else:
                bottom = top
                i += 1
            if bottom <= previous_top:
                break
            previous_top = top
        else:
            cuts.append(cut)
    assert cuts == list(range(cuts[0], len(word) + 1))
    return cuts


def state(word, cuts):
    size = len(word)
    start = size - 1
    while start > 0 and word[start - 1] < word[start]:
        start -= 1
    return size - cuts[0], size - start


def child_states(label):
    length, run = label
    yield length + 1, run + 1
    yield (2 if run == 1 else length + 1), 1
    for suffix_size in range(2, length + 1):
        increasing = min(run, suffix_size)
        yield increasing, increasing


def exhaustive_counts(limit):
    counts = [1]
    examined = 0
    checked_insertions = 0
    for size in range(1, limit + 1):
        accepted = 0
        for word in permutations(range(1, size + 1)):
            examined += 1
            if not freely_braided(word):
                continue
            accepted += 1
            if size == limit:
                continue
            cuts = active_cuts(word)
            actual_cuts = []
            actual_states = Counter()
            for cut in range(size + 1):
                child = word[:cut] + (size + 1,) + word[cut:]
                checked_insertions += 1
                if freely_braided(child):
                    actual_cuts.append(cut)
                    actual_states[state(child, active_cuts(child))] += 1
            assert actual_cuts == cuts, word
            assert actual_states == Counter(child_states(state(word, cuts))), word
        counts.append(accepted)
    return counts, examined, checked_insertions


def tree_counts(limit):
    counts = [1, 1]
    states = Counter({(1, 1): 1})
    for size in range(2, limit + 1):
        following = Counter()
        for label, count in states.items():
            for child in child_states(label):
                following[child] += count
        states = following
        counts.append(sum(states.values()))
    return counts


def formula_counts(limit):
    numerator = (1, -2, 0, 2, -3, 1)
    denominator = (1, -3, 2, 1, -4, 3, -1)
    quotient = []
    for k in range(limit + 1):
        coefficient = numerator[k] if k < len(numerator) else 0
        for j in range(1, min(k, len(denominator) - 1) + 1):
            coefficient -= denominator[j] * quotient[k - j]
        quotient.append(coefficient)
    counts = [quotient[0]]
    for n in range(1, limit + 1):
        count = 0
        for k in range(1, n + 1):
            # Lagrange inversion for x=z/(1-x) gives the coefficient of x**k.
            coefficient, remainder = divmod(k * comb(2 * n - k - 1, n - k), n)
            assert remainder == 0
            count += quotient[k] * coefficient
        counts.append(count)
    return counts


def main():
    patterns = {word for word in permutations(range(1, 5)) if not freely_braided(word)}
    assert patterns == {(3, 4, 2, 1), (4, 2, 3, 1), (4, 3, 1, 2), (4, 3, 2, 1)}
    small, examined, insertions = exhaustive_counts(8)
    tree = tree_counts(64)
    formula = formula_counts(64)
    assert small == tree[:9], (small, tree[:9])
    assert tree == formula
    print(f'Checked all 24 patterns of size 4 and all {examined} permutations of sizes 1 through 8.')
    print(f'Checked {insertions} maximum insertions by direct inversion-triple tests.')
    print(f'Exact counts for sizes 0 through 8: {small}')
    print(f'The generating tree and rational formula agree through size 64. Count at size 64: {formula[64]}')


if __name__ == '__main__':
    main()
