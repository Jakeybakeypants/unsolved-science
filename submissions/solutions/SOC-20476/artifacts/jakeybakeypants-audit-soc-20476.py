import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.5502/ijw.v1i1.18", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.5502/ijw.v1i1.18"
        print(work["display_name"])


def outcome(model, x, u, mediator):
    return mediator if model == "mediated" else x ^ u


if __name__ == "__main__":
    check_source()
    models = ("mediated", "confounded")
    nuisance = (0, 0, 0, 1)
    natural = [tuple((x, x ^ u, outcome(model, x, u, x ^ u))
                     for x in (0, 1) for u in nuisance) for model in models]
    assert natural[0] == natural[1]
    assert {(x, m) for x, m, _ in natural[0]} == {(0, 0), (0, 1), (1, 0), (1, 1)}
    totals = tuple(Fraction(sum(y for x, _, y in natural[0] if x == arm), 4)
                   for arm in (0, 1))
    assert totals[1] - totals[0] == Fraction(1, 2)
    controlled = tuple({outcome(model, x, u, 1) - outcome(model, x, u, 0)
                        for x in (0, 1) for u in nuisance} for model in models)
    assert controlled == ({1}, {0})
    print("Same observed distribution and treatment contrast 1/2. Mediator contrasts: 1 vs 0.")
