"""Synthetic chronological transmission test. This is not archival data."""
import argparse
import json
import re
from urllib.request import Request, urlopen

WORK = "W3110897464"
TITLE_PATTERN = (
    r"theological anthropology\s*:\s*open questions (?:in|of) "
    r"the greek spiritual tradition"
)
ORDERED = (("A", "B", 10), ("B", "C", 20), ("C", "D", 30))
REVERSED = (("A", "B", 30), ("B", "C", 20), ("C", "D", 10))


def static_signature(rows):
    return frozenset((a, b) for a, b, _ in rows), sorted(t for _, _, t in rows)


def earliest_attestations(rows, origin):
    """Propagate in exact time order; a tie cannot extend a chain."""
    earliest = {origin: float("-inf")}
    for sender, receiver, date in sorted(rows, key=lambda row: row[2]):
        if sender in earliest and earliest[sender] < date:
            earliest.setdefault(receiver, date)
    return earliest


def source_check():
    req = Request("https://api.openalex.org/works/" + WORK,
                  headers={"User-Agent": "UnsolvedScience/HUM-20091"})
    with urlopen(req, timeout=20) as response:
        record = json.load(response)
    assert record["id"] == "https://openalex.org/" + WORK
    assert re.fullmatch(TITLE_PATTERN, record["title"].strip(), re.I)
    print("Catalog OpenAlex work confirmed:", record["title"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        source_check()
    assert static_signature(ORDERED) == static_signature(REVERSED)
    assert earliest_attestations(ORDERED, "A")["D"] == 30
    assert "D" not in earliest_attestations(REVERSED, "A")
    assert "C" not in earliest_attestations((("A", "B", 10), ("B", "C", 10)), "A")
    print("[PASS] Same static directed graph and date multiset; only ordered events support A-to-D transmission.")


if __name__ == "__main__":
    main()
