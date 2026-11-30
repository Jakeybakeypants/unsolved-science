import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1080/00207543.2024.2432463", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1080/00207543.2024.2432463"
        print(work["display_name"])


if __name__ == "__main__":
    check_source()
    ready = (0, 1, 2, 3)
    immediate = ready
    batched = (1, 1, 3, 3)
    delay = [tuple(dispatch - arrival for dispatch, arrival in zip(policy, ready))
             for policy in (immediate, batched)]
    assert [sum(time <= 3 for time in policy) for policy in (immediate, batched)] == [4, 4]
    means = tuple(Fraction(sum(policy), len(ready)) for policy in delay)
    on_time = tuple(sum(wait == 0 for wait in policy) for policy in delay)
    assert means == (0, Fraction(1, 2))
    assert on_time == (4, 2)
    print("Dispatches: 4 each. Mean delays:", *means, "| On-time:", *on_time)
