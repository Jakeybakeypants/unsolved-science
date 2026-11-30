"""Exact toy comparison: aggregate balance does not establish dyad reciprocity."""
import argparse
from itertools import combinations
import json
import re
from urllib.request import Request, urlopen

WORK = "W2938970529"
TITLE_WORDS = ("global", "history", "structures", "strategies", "open", "problems")
REGIONS = range(3)
PAIRS = tuple(combinations(REGIONS, 2))
CYCLE = ((0, 2, 0), (0, 0, 2), (2, 0, 0))
BIDIRECTIONAL = ((0, 1, 1), (1, 0, 1), (1, 1, 0))


def aggregates(weights):
    return (
        tuple(map(sum, weights)),
        tuple(sum(weights[a][b] for a in REGIONS) for b in REGIONS),
        tuple(weights[a][b] + weights[b][a] for a, b in PAIRS),
    )


def reciprocal_dyads(weights):
    return sum(weights[a][b] > 0 and weights[b][a] > 0 for a, b in PAIRS)


def source_check():
    req = Request("https://api.openalex.org/works/" + WORK,
                  headers={"User-Agent": "UnsolvedScience/HUM-20005"})
    with urlopen(req, timeout=20) as response:
        record = json.load(response)
    assert record["id"] == "https://openalex.org/" + WORK
    assert tuple(re.findall(r"[a-z]+", record["title"].casefold())) == TITLE_WORDS
    print("Catalog OpenAlex work confirmed:", record["title"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        source_check()
    assert aggregates(CYCLE) == aggregates(BIDIRECTIONAL) == ((2, 2, 2),) * 3
    assert reciprocal_dyads(CYCLE) == 0
    assert reciprocal_dyads(BIDIRECTIONAL) == 3
    print("[PASS] Same regional totals and undirected dyad weights; direct reciprocal dyads 0 vs 3.")


if __name__ == "__main__":
    main()
