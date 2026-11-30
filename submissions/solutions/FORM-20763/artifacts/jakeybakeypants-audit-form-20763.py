"""Distinguish one-way equidistribution from an area/dinv involution."""
import argparse
from collections import Counter
from itertools import combinations, product
import json
from urllib.error import URLError
from urllib.request import urlopen


def statistics(path):
    return sum(path), sum(a - b in (0, 1) for a, b in combinations(path, 2))


def exact():
    paths = {a for a in product(range(3), repeat=3)
             if a[0] == 0 and all(y <= x + 1 for x, y in zip(a, a[1:]))}
    stats = {statistics(a): a for a in paths}
    assert len(paths) == len(stats) == 5
    assert set(stats) == {(0, 3), (1, 1), (1, 2), (2, 1), (3, 0)}
    matching = {
        (0, 3): (3, 0), (3, 0): (0, 3),
        (1, 1): (2, 1), (2, 1): (1, 2), (1, 2): (1, 1),
    }
    move = {stats[src]: stats[dst] for src, dst in matching.items()}
    assert set(move) == set(move.values()) == paths
    assert all(statistics(src)[0] == statistics(dst)[1] for src, dst in move.items())
    failures = Counter()
    for src, dst in move.items():
        failures["reverse statistic"] += statistics(src)[1] != statistics(dst)[0]
        failures["involution"] += move[dst] != src
    assert failures == {"reverse statistic": 2, "involution": 3}
    print("Five Dyck paths. One-way statistic check passes on all five.")
    print("Reverse statistic failures: 2. Involution failures: 3.")



def dyck_statistics(word):
    level = 0
    area_word = []
    for step in word:
        if step == "N":
            area_word.append(level)
            level += 1
        else:
            level -= 1
        if level < 0:
            return None
    return statistics(area_word) if level == 0 else None


def sweep(word):
    level = 0
    steps = []
    for index, step in enumerate(word):
        level += 1 if step == "N" else -1
        steps.append((level, index, step))
    return "".join(step for _, _, step in sorted(steps, reverse=True))


def exact_published_sweep():
    # Armstrong-Loehr-Warrington: sort by end-step level and index.
    paths = {}
    for steps in product("NE", repeat=8):
        word = "".join(steps)
        stats = dyck_statistics(word)
        if stats is not None:
            paths[word] = stats
    images = {word: sweep(word) for word in paths}
    assert len(paths) == 14
    assert set(images.values()) == set(paths)
    assert all(paths[dst][0] == paths[src][1] for src, dst in images.items())
    assert sum(paths[dst][1] != paths[src][0] for src, dst in images.items()) == 4
    word = "NNNEEENE"
    assert paths[word] == (3, 2)
    assert images[word] == "NENNENEE" and paths[images[word]] == (2, 2)
    assert images[images[word]] == "NNEENNEE"
    print("Published Dyck sweep: 14 paths; one-way check passes on all 14; full swap fails on 4.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact()
    exact_published_sweep()
    if not args.offline:
        try:
            with urlopen("https://api.openalex.org/works/W2578503805", timeout=10) as reply:
                work = json.load(reply)
        except URLError as error:
            parser.exit(1, f"OpenAlex lookup failed: {error}\n")
        assert work["id"] == "https://openalex.org/W2578503805"
        assert work["display_name"].casefold() == "an open problem in the combinatorics of macdonald polynomials"
        print("OpenAlex verified:", work["display_name"])


if __name__ == "__main__":
    main()
