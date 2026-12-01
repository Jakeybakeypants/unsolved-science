from functools import cache
from math import factorial


def pairwise_arc_consistency(domains):
    active = [set(domain) for domain in domains]
    while True:
        revised = [
            {a for a in domain if all(
                i == j or any(a != b for b in other)
                for j, other in enumerate(active)
            )}
            for i, domain in enumerate(active)
        ]
        if revised == active:
            return revised
        active = revised


def exact_global_support(domains):
    n = len(domains)

    @cache
    def completions(i, used):
        if i == n:
            return 1
        return sum(completions(i + 1, used | (1 << a))
                   for a in domains[i] if not (used & (1 << a)))

    supported = [set() for _ in domains]
    reachable = {0}
    for i, domain in enumerate(domains):
        following = set()
        for used in reachable:
            for a in domain:
                bit = 1 << a
                if not (used & bit) and completions(i + 1, used | bit):
                    supported[i].add(a)
                    following.add(used | bit)
        reachable = following
    return completions(0, 0), supported


def report(label, domains):
    local = pairwise_arc_consistency(domains)
    count, global_support = exact_global_support(domains)
    assert local == [set(domain) for domain in domains]
    local_size = sum(map(len, local))
    global_size = sum(map(len, global_support))
    print(f'{label}: exact solutions={count:,}; pairwise-supported values={local_size}; globally supported values={global_size}')
    return count, local_size, global_size, global_support[-1]


def main():
    shared = tuple(range(11))
    assert report('Pigeonhole instance', [shared] * 12) == (0, 132, 0, set())
    assert report('Satisfiable instance', [shared] * 11 + [tuple(range(12))]) == (factorial(11), 133, 122, {11})
    print('On the satisfiable instance, pairwise arc consistency retains 12 values for the last variable; only value 11 has a complete witness.')
    print('This tests certificate semantics, not an implemented catalog adapter.')


if __name__ == '__main__':
    main()
