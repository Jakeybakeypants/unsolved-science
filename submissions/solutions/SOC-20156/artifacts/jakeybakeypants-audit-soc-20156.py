import argparse
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1177/01492063221148992", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1177/01492063221148992"
        print(work["display_name"])


def advantage(high_premium):
    low_cost = 1
    high_cost = 3
    return high_premium + low_cost - high_cost


if __name__ == "__main__":
    check_source()
    assert advantage(0) == -2
    assert advantage(2) == 0
    assert advantage(3) == 1
    print("High-quality payoff advantage: -2 with same signal; +1 with a distinct premium of 3.")
