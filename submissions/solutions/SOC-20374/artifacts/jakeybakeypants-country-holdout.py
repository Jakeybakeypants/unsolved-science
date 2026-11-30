"""Exact synthetic SOC-20374 counterexample; not the article's panel data."""
import argparse
import json
import urllib.request

DOI = "10.1016/j.intman.2023.101068"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        req = urllib.request.Request(
            f"https://api.crossref.org/works/{DOI}",
            headers={"User-Agent": "UnsolvedScience-SOC-20374-source-check/1.0"},
        )
        with urllib.request.urlopen(req, timeout=25) as response:
            m = json.load(response)["message"]
        assert m["DOI"].casefold() == DOI and "corruption control" in m["title"][0].casefold()
        print("Crossref verified:", m["title"][0])

    # Each row is (country, unique institution ID, synthetic outcome).
    panel = [(c, f"{c}-{i}", y) for c, y in zip("ABCD", (0, 1, 0, 1)) for i in (0, 1)]

    def scores(train, test):
        assert {x[1] for x in train}.isdisjoint(x[1] for x in test)
        labels = {c: y for c, _, y in train}
        return sum(labels.get(c, 0) == y for c, _, y in test), sum(y == 0 for _, _, y in test)

    w_train, w_test = panel[::2], panel[1::2]
    g_train, g_test = panel[:4], panel[4:]
    group_set = lambda rows: {x[0] for x in rows}
    assert group_set(w_train) == group_set(w_test)
    assert group_set(g_train).isdisjoint(group_set(g_test))
    assert scores(w_train, w_test) == (4, 2)
    assert scores(g_train, g_test) == (2, 2)
    print("Institution split, country lookup vs baseline:", scores(w_train, w_test))
    print("Country split, country lookup vs baseline:", scores(g_train, g_test))
    print("[PASS] exact held-out-country acceptance counterexample")


if __name__ == "__main__":
    main()
