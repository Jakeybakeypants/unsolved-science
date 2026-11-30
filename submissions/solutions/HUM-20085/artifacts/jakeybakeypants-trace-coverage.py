"""Exact regression for finite traces vs. all-trace agreement in a toy model."""
import argparse
from collections import deque
from itertools import product
import json
from urllib.request import Request, urlopen

DOI = "10.1007/s10516-023-09704-z"
TITLE = "Central Themes and Open Questions in the Philosophy of Computer Science"
ALPHABET = ("tick", "reset")
NEXT = ((1, 0), (2, 0), (3, 0), (3, 0))
REFERENCE = (NEXT, (0, 0, 0, 0))
CANDIDATE = (NEXT, (0, 0, 0, 1))


def trace(machine, word):
    transitions, output = machine
    current = 0
    result = [output[current]]
    for event in word:
        current = transitions[current][ALPHABET.index(event)]
        result.append(output[current])
    return tuple(result)


def first_difference(reference, candidate):
    """Reachability over pairs; returns shortest distinguishing word or None."""
    left, left_out = reference
    right, right_out = candidate
    queue = deque([((0, 0), ())])
    seen = {(0, 0)}
    while queue:
        (p, q), word = queue.popleft()
        if left_out[p] != right_out[q]:
            return word
        for i, event in enumerate(ALPHABET):
            pair = (left[p][i], right[q][i])
            if pair not in seen:
                seen.add(pair)
                queue.append((pair, word + (event,)))
    return None


def source_check():
    req = Request("https://api.crossref.org/works/" + DOI,
                  headers={"User-Agent": "UnsolvedScience/HUM-20085"})
    with urlopen(req, timeout=20) as response:
        record = json.load(response)["message"]
    assert record["DOI"].casefold() == DOI
    assert record["title"][0].casefold() == TITLE.casefold()
    print("Primary DOI metadata confirmed:", record["title"][0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        source_check()
    tested = [word for n in range(3) for word in product(ALPHABET, repeat=n)]
    assert len(tested) == 7
    assert all(trace(REFERENCE, word) == trace(CANDIDATE, word) for word in tested)
    witness = first_difference(REFERENCE, CANDIDATE)
    assert witness == ("tick", "tick", "tick")
    assert trace(REFERENCE, witness) == (0, 0, 0, 0)
    assert trace(CANDIDATE, witness) == (0, 0, 0, 1)
    assert first_difference(REFERENCE, REFERENCE) is None
    print("[PASS] Seven bounded traces agree; exact product exploration finds divergence at", witness)


if __name__ == "__main__":
    main()
